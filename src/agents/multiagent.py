# Reading guide: start at handle_customer_message() near the bottom.
# Follow plan_route(), dispatch(), then compose_reply() to see one request move through the app.
# Setup and Prerequisites
# Install dependencies from a terminal: pip install "crewai[litellm]" python-dotenv

# Imports and environment settings
import os
from pathlib import Path
from typing import List, Optional
from dotenv import load_dotenv
from pydantic import BaseModel, Field

# Load API key. CrewAI also needs a writable folder for local run data.
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
os.environ.setdefault("CREWAI_STORAGE_DIR", str(Path(__file__).resolve().parent / ".crewai" / "multiagent"))


# A Crew groups agents and tasks. Calling kickoff() starts the work.
# CrewAI fills placeholders like {message} in task descriptions from the inputs dictionary.
def run_crew(crew: "Crew", inputs: Optional[dict] = None):
    """Run a CrewAI crew with optional kickoff inputs."""
    if inputs is None:
        return crew.kickoff()
    return crew.kickoff(inputs=inputs)


ROUTER_MODEL = "openai/gpt-oss-120b"     # routing quality matters most here
WORKER_MODEL = "openai/gpt-oss-20b"      # fast + cheap for tool use and writing


# The LLM (large language model) generates each agent's responses.
# The groq/ prefix selects the provider. Lower temperature reduces variation in the output.
def groq_llm(model: str, temperature: float = 0.0):
    """Create a CrewAI LLM backed by Groq."""
    from crewai import LLM

    return LLM(
        model=f"groq/{model}",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=temperature,
    )


router_llm = groq_llm(ROUTER_MODEL, temperature=0.0)
worker_llm = groq_llm(WORKER_MODEL, temperature=0.2)

# Define the routing contract


# These Pydantic models describe the data passed between routing and dispatch.
# A SubTask is a proposed assignment. dispatch() turns it into an executable CrewAI Task.
class SubTask(BaseModel):
    """One unit of work the Coordinator hands to ONE specialist."""
    specialist: str = Field(description="Specialist name from the routing instructions.")
    instruction: str = Field(description="A self-contained instruction for that specialist.")

class RoutingPlan(BaseModel):
    """The Coordinator's decomposition of the customer's message."""
    customer_intent: str = Field(description="One sentence describing what the customer wants.")
    subtasks: List[SubTask] = Field(description="1-3 sub-tasks. Only the specialists actually needed.")

# Define Agents
from crewai import Agent, Process, Task, Crew

# An Agent describes who does the work. The role names the job, the goal describes
# the outcome, and the backstory gives the model context for its decisions.
# The researcher and writer are separate examples outside the customer support flow.
researcher_agent = Agent(
    role="Researcher",
    goal="Find the best resources for the user's query",
    backstory="You are an expert researcher who can search the web and extract relevant info.",
    llm=worker_llm, allow_delegation=False, verbose=True,
    max_iter=5,
)

writer_agent = Agent(
    role="Writer",
    goal="Produce a well‑structured response based on research",
    backstory="You are a clear, engaging writer who synthesizes information into a final answer.",
    llm=worker_llm, allow_delegation=False, verbose=True,
    max_iter=5,
)

from crewai.tools import tool


# @tool exposes a Python function to an agent. Its docstring tells the model when
# to call it, and the type hint describes the input. This lookup uses local sample data.
@tool("Lookup Store Policy")
def lookup_store_policy(query: str) -> str:
    """Look up store policies for shipping, delivery charges, payment, accounts, or opening hours."""
    policies = {
        "shipping": "Standard delivery: 3-5 business days, flat fee $5.95. Free delivery on orders of $75 or more.",
        "delivery": "Standard delivery: 3-5 business days, flat fee $5.95. Free delivery on orders of $75 or more.",
        "payment": "We accept major credit cards, debit cards, PayPal, and Apple Pay.",
        "account": "Customers can manage addresses and payment methods from the Account page.",
        "hours": "Customer support is available Monday-Friday, 9:00 AM-6:00 PM local time.",
    }

    topic = query.lower()
    matches = [answer for keyword, answer in policies.items() if keyword in topic]
    return " ".join(dict.fromkeys(matches)) if matches else (
        "No specific policy matched that question. Ask the customer to clarify whether they need "
        "shipping, delivery, payment, account, or opening-hours information."
    )


# The tools list gives this agent access to the policy lookup. The model decides when to use it.
# max_iter limits reasoning steps per task. verbose enables detailed execution logs.
general_agent = Agent(
    role="General Enquiry Specialist",
    goal="Answer shop-level questions about shipping, hours, payment and accounts.",
    backstory="The friendly front desk of the store. Short, warm, accurate answers.",
    tools=[lookup_store_policy],
    llm=worker_llm, allow_delegation=False, verbose=True,
    max_iter=5,
)

composer_agent = Agent(
    role="Response Composer",
    goal="Turn the specialists' raw findings into ONE clear, friendly reply to the customer.",
    backstory=(
        "A customer-experience writer. You merge several internal notes into a single message, "
        "never mention agents or internal systems, and keep it under 150 words."
    ),
    llm=worker_llm, allow_delegation=False, verbose=True,
    max_iter=5,
)

# Define Tasks
# A Task describes what to do, expected_output guides the answer, and agent assigns the work.
# These example tasks only run if included in a crew that calls kickoff().
research_task = Task(
    description="Search the web for the latest trends, key players, and notable news on {topic}.",
    expected_output="A list of relevant sources with summaries.",
    agent=researcher_agent
)
write_task = Task(
    description="Write a concise, engaging response summarizing the research and answering the user's query.",
    expected_output="A well‑structured answer with citations.",
    agent=writer_agent
)

# Add a Coordinator Agent
# The coordinator proposes a plan in text. With allow_delegation=False, Python handles
# the handoff to each specialist in dispatch().
coordinator = Agent(
    role="Coordinator",
    goal=(
        "Read the customer's message, work out what they actually need, and split it into "
        "sub-tasks for the right specialists. Never answer the customer yourself."
    ),
    #goal="Orchestrate the workflow between agents and ensure task completion",
    backstory="You are the project manager who assigns tasks, monitors progress, and ensures the final output meets the user's needs.",
    allow_delegation=False,
    verbose=True,
    llm=router_llm,
    max_iter=5,
)

# Reuse one configuration for three roles. These agents lack access to customer records,
# so they can suggest next steps but cannot confirm an order or refund status.
def support_agent(role: str, goal: str) -> Agent:
    return Agent(
        role=role,
        goal=goal,
        backstory=(
            "You have no access to order records, return policies or refund records. "
            "State what cannot be verified and suggest contacting store support. "
            "Never invent statuses, eligibility, deadlines or amounts."
        ),
        llm=worker_llm, allow_delegation=False, max_iter=5,
    )


# The keys are the names the coordinator can choose. For example, 'refund' maps
# to the Agent instance that will receive the refund question.
AGENT_REGISTRY = {
    "order_status": support_agent("Order Specialist", "Help with tracking and order status."),
    "returns": support_agent("Returns Specialist", "Help customers request a return."),
    "refund": support_agent("Refund Specialist", "Help customers follow up on refunds."),
    "general": general_agent,
}
SPECIALISTS = list(AGENT_REGISTRY)

# Plan route
def plan_route(message: str, history_text: str) -> RoutingPlan:
    routing_task = Task(
        description=(
            "Recent conversation (may be empty):\n{history}\n\n"
            "New customer message:\n\"{message}\"\n\n"
            f"Choose the specialist(s) from {SPECIALISTS} needed to answer it, and write one "
            "self-contained instruction per specialist. Carry over any order number, customer id "
            "or product name from the conversation into the instruction, because the specialists "
            "cannot see the chat. Output 1-3 sub-tasks only."
        ),
        expected_output=(
            "Return ONLY valid JSON with a customer_intent string and a subtasks array. "
            "Each subtask must contain specialist and instruction strings. "
            "Do not call tools or use markdown."
        ),
        agent=coordinator,
    )

    # Process.sequential runs tasks in their listed order within a crew. This crew has one task.
    routing_crew = Crew(agents=[coordinator], tasks=[routing_task],
                        process=Process.sequential, verbose=False)
    result = run_crew(routing_crew, {"message": message, "history": history_text})

    # result.raw contains the model's text. Parse JSON locally and check its fields and types.
    # The prompt requests 1-3 assignments, but the schema does not enforce that count.
    try:
        plan = RoutingPlan.model_validate_json(result.raw)
    except ValueError:
        plan = None
    # If parsing fails, send the original question to the general specialist.
    if plan is None:                                     # guard 1
        plan = RoutingPlan(customer_intent="Unclear request",
                           subtasks=[SubTask(specialist="general", instruction=message)])

    # Discard unknown specialist names before dictionary lookup. Use general if none remain.
    plan.subtasks = [s for s in plan.subtasks if s.specialist in AGENT_REGISTRY] or \
                    [SubTask(specialist="general", instruction=message)]   # guard 2
    return plan

# Dispatch
def dispatch(plan: RoutingPlan) -> List[dict]:
    findings = []
    # This Python loop runs one crew at a time. Each specialist sees its assignment
    # and the overall intent, so the coordinator must include relevant details like order IDs.
    for sub in plan.subtasks:
        agent = AGENT_REGISTRY[sub.specialist]
        
        task = Task(
            description=(
                f"Customer's overall intent: {plan.customer_intent}\n"
                f"Your assignment: {sub.instruction}\n"
                "Use available tools only when relevant. Disclose unavailable data. If a needed detail (order number, product name) "
                "is missing, say precisely what you need instead of inventing it."
            ),
            expected_output="A short factual note (max 80 words) with the data you found.",
            agent=agent,
        )
        # A brand-new one-agent crew, created at RUN TIME for this sub-task only.
        crew = Crew(agents=[agent], tasks=[task], process=Process.sequential, verbose=True)
        findings.append({"specialist": sub.specialist, "note": str(run_crew(crew))})

    return findings

# Compose reply
def compose_reply(message: str, findings: List[dict]) -> str:
    # Pass specialist notes explicitly because the composer runs in a separate crew.
    notes = "\n\n".join(f"[{f['specialist']}] {f['note']}" for f in findings)
    task = Task(
        description=(
            "The customer asked:\n\"{message}\"\n\n"
            "Internal notes from the specialist desks:\n{notes}\n\n"
            "Write ONE reply to the customer. Merge the notes, keep every number and date exactly "
            "as given, never mention internal desks or tools, and finish with a short offer of "
            "further help."
        ),
        expected_output="A friendly customer-facing reply under 150 words.",
        agent=composer_agent,
    )
    crew = Crew(agents=[composer_agent], tasks=[task], process=Process.sequential, verbose=False)
    return str(run_crew(crew, {"message": message, "notes": notes}))

def handle_customer_message(message: str, history: Optional[list] = None):
    """The full Coordinator Pattern pipeline. Returns (reply_text, routing_trace_markdown)."""
    # The caller supplies chat history. Only the four most recent entries go to the coordinator.
    history = history or []
    history_text = "\n".join(f"{m['role']}: {m['content']}" for m in history[-4:]) \
                   or "(no earlier messages)"

    plan     = plan_route(message, history_text)      # stage 1: decide
    findings = dispatch(plan)                         # stage 2: dispatch
    reply    = compose_reply(message, findings)       # stage 3: compose

    # Keep the routing trace separate so a developer can inspect the selected specialists
    # without including internal notes in the customer reply.
    trace = [f"**Intent:** {plan.customer_intent}", "", "**Routed to:**"]
    for f in findings:
        trace.append(f"- `{f['specialist']}` -> {f['note'][:120]}...")
    return reply, "\n".join(trace)

# Running this file directly starts the example and makes live model calls.
# Importing the module skips this example.
if __name__ == "__main__":
    reply, trace = handle_customer_message("Where is order 7 and what are your delivery charges?")
    print("REPLY TO CUSTOMER:", reply, sep="\n")
    print("ROUTING TRACE:", trace, sep="\n")
