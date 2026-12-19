# Install dependencies from a terminal: pip install gradio python-dotenv
import gradio as gr
import os
from dotenv import load_dotenv
from chat_examples import build_chat
from groq import APIConnectionError, APIStatusError, AsyncGroq

# Load API key
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

async def chat_with_groq(message, history):
    messages = []
    for item in history:
        content = item["content"]
        if isinstance(content, list):
            content = "".join(
                part if isinstance(part, str) else part.get("text", "")
                for part in content
            )
        messages.append({"role": item["role"], "content": content})
    messages.append({"role": "user", "content": message})
    try:
        response = await client.chat.completions.create(
            messages=messages,
            model="openai/gpt-oss-20b",
            temperature=0.7,
            max_completion_tokens=1024,
        )
    except APIConnectionError as exc:
        raise gr.Error("Could not connect to Groq. Please retry.") from exc
    except APIStatusError as exc:
        detail = {
            401: "Check your API key.",
            413: "The conversation is too long. Start a new chat.",
            429: "Rate limit reached. Wait before sending another message.",
        }.get(exc.status_code, "Check the terminal for details.")
        raise gr.Error(f"Groq returned HTTP {exc.status_code}. {detail}") from exc
    if not response.choices or not response.choices[0].message.content:
        raise gr.Error("Groq returned no answer. Try a shorter question.")
    return response.choices[0].message.content


if __name__ == "__main__":
    client = AsyncGroq(api_key=GROQ_API_KEY)
    build_chat(chat_with_groq).launch(share=True)

