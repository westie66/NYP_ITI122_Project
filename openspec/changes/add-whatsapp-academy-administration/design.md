# Design

## Context

The supplied CADC training kit contains SOP-CADC-ADM-003 v3.0 and six companion PDFs, three approved Excel document templates with sample PDFs, a manual tracker, and two CSV seeds. The user's request defines the automation scope. The kit supplies course facts, SOP rules and layouts. The tracker README describes historical handling, including email cancellations, while the operational cancellation channel for this change is WhatsApp.

## Resource ownership and integration boundaries

IDs come from the supplied Labels for Resources and Owners document. The labels describe the manual operation and kit resources. The requested workflow determines how the application uses them.

| Resources | Owner | Application use |
| --- | --- | --- |
| R1 learner details and evidence | SH1 Learner | Collect through WhatsApp for enrolment and evidence checks. |
| R2 WhatsApp Business, R3 Admissions inbox | SH2 Course Administration Executive | Use WhatsApp for inbound learner workflows and the Admissions sender for invoice PDFs. Exercise both channels through the kit simulators. Inbound email screenshots and cancellations are part of the manual operation. |
| R4 Leads, R5 Enrolments, R6 Payments, R7 Cancellations | SH2 Course Administration Executive | Replace with linked database records. Retain staff ownership of decisions and overdue follow-up. |
| R8 SOP, R9 Reply Templates and FAQ, R10 Funding Guide and Fee Notices, R11 Terms | SH3 Operations Manager | Version approved material for answers, checks, fees and cancellation policy. |
| R12 Invoice, R13 Receipt, R14 Credit Note, R15 PayNow account | SH4 Accounts | Render approved templates and validate screenshots against invoices and evidence history. R15 has no bank feed in the assignment. Accounts owns payment exceptions and executes cash refunds. |
| R16 Course Catalogue and Class Schedule, R17 Certificate Register, R18 Joining Instructions | SH5 Academic team and Admissions | Use the catalogue and imported schedule for offers, import certificates for prerequisites, and attach joining instructions after confirmation. |
| R19 Careers in Dental Support guide | SH8 Cendana Dental Group HR | Use approved material for career questions. |
| R20 MySkillsFuture, R21 UTAP portal | SH6 SkillsFuture Singapore, SH7 NTUC | Explain applicable learner steps from approved documents. Learners act in these portals, which have no APIs in the kit. |

## Goals / Non-Goals

**Goals**  
Run the five workflows around the clock with reproducible policy decisions, durable state and recoverable delivery.

**Non-Goals**  
Accounts executes PayNow refunds outside the webhook. The cancellation turn records the refund obligation and sends the credit note. Learners cancel their own SkillsFuture claims on MySkillsFuture.

## Component architecture

The learner frontend is the Academy WhatsApp Business chat. The staff frontend is an authenticated case queue with an on-demand report action. The kit's WhatsApp and email simulators exercise inbound learner messages and outbound chats and emails through channel adapters.

```mermaid
flowchart TD
    Learner["Learner frontend<br/>WhatsApp Business chat"]
    StaffUI["Staff frontend<br/>Case queue and report request"]
    WA["WhatsApp adapter<br/>Kit WhatsApp simulator"]
    Email["Email adapter<br/>Kit email simulator"]
    Learner <-->|Messages and screenshots| WA

    subgraph App["Python 3.10+ application with LangGraph orchestration"]
        Intake["Synchronous webhook<br/>Authenticate, deduplicate, record lead"]
        Intent["Intent classification agent<br/>Route each intent on every inbound message"]
        Enquiry["Enquiry agent"]
        Enrol["Enrolment agent"]
        Payment["Payment evidence agent"]
        Cancel["Cancellation agent"]
        Report["POST /admin/report<br/>Outstanding payments and ongoing courses"]
        subgraph Tools["Application tools and workflow services"]
            Retrieve["RAG retrieval and class availability"]
            Rules["Identity, eligibility, seat and fee rules"]
            Evidence["Screenshot field extraction and invoice checks"]
            Booking["Enrolment, payment and cancellation updates"]
            Render["Document renderer<br/>Invoice, receipt and credit note templates"]
            Cases["Staff hand-off service<br/>Record and route exception"]
            Delivery["Synchronous delivery service"]
        end
    end

    Docs["Approved Academy PDFs and Fee Notices"]
    Index["Document ingestion and indexing"]
    KB["RAG knowledge base<br/>Approved document revisions and passages"]
    CSV["Class Schedule and Certificate Register CSVs"]
    Importer["Seed importer"]
    DB["PostgreSQL<br/>Contacts, leads, bookings, payments, cases and delivery records"]
    Files["Private artifact storage<br/>Screenshots and rendered documents"]
    Executive["Course Administration Executive<br/>E1 complaints and E4 identity"]
    Accounts["Accounts<br/>E2 payment exceptions"]

    WA --> Intake --> Intent
    Intake --> DB
    Intent --> Enquiry & Enrol & Payment & Cancel
    Intent --> Cases
    Enquiry --> Retrieve & Cases
    Enquiry --> Delivery
    Enrol --> Rules & Booking
    Payment --> Evidence & Booking
    Evidence --> Cases
    Cancel --> Rules & Booking
    Rules --> Cases
    Docs --> Index --> KB
    Retrieve --> KB & DB
    Rules --> DB
    Evidence --> DB & Files
    Booking --> DB & Render & Delivery
    Render --> Files & Delivery
    CSV --> Importer --> DB
    Cases --> DB
    Cases <--> StaffUI
    Cases --> Delivery
    StaffUI <-->|Assigned E1 and E4 cases| Executive
    StaffUI <-->|Assigned E2 cases| Accounts
    StaffUI --> Report
    Runner["Scenario runner<br/>Supplies report time now"] --> Report
    Report --> DB & Delivery
    Delivery <--> DB
    Delivery --> WA & Email
    Email -->|Documents and joining instructions| Learner
    Email -->|Reports and credit notes| Executive
    Email -->|Reports, receipts and credit notes| Accounts
```

Agents interpret messages, gather missing information and call the corresponding tools. Workflow services enforce SOP rules and commit state changes. A failed check can produce a learner reply or a staff case, depending on the SOP outcome. The webhook completes the required writes, document rendering, emails and WhatsApp reply before returning success. Staff cases and delivery outcomes are recorded in PostgreSQL.

## Decisions retained by staff

The hand-off service creates a case with the reason code, relevant booking or evidence references, and an audit trail. For E1, E2 and E4 it sends the holding reply and finishes the turn immediately as a routed exception. Staff review is separate from the request. Identity-related holding replies omit enrolment details.

| Decision | Trigger and route | Staff action |
| --- | --- | --- |
| Complaint, dispute or request for a person | The intent classification agent detects it and the hand-off service assigns **E1** to the **Course Administration Executive (SH2)**. | The executive takes over the conversation and refers complaint or policy decisions to the **Operations Manager (SH3)** where required. |
| Wrong PayNow payee, overpayment or reused evidence | The payment agent submits extracted fields to the invoice check tool. A qualifying exception opens **E2** for **Accounts (SH4)**. | Accounts reviews the evidence, determines the correct treatment and records the decision. The automated check does not credit the exception or issue a receipt. |
| Unverified identity for a cancellation or personal-data request | The identity tool cannot match the required details. The hand-off service assigns **E4** to the **Course Administration Executive (SH2)**. | The executive verifies identity through the approved process or declines the request. The application withholds records and leaves the enrolment unchanged on that turn. |

An unanswered enquiry goes to the executive under E3 while routine replies remain available. E5 notifies Operations about attempted rule overrides or requests for other learners' data. E6 sends eligible CDSA-600 applications to Admissions for its decision. Accounts executes the PayNow refund after the application completes an eligible cancellation and issues the credit note. The executive decides how to follow up on overdue balances from the staff report.

## How the architecture addresses each pain point

| Pain point from the proposal | Components and their responsibilities |
| --- | --- |
| **Enquiry and lead capture.** Overnight queue, fragmented source lookup and manual lead entry. | The **WhatsApp adapter and webhook** receive messages around the clock and record first and last contact. The **intent classification agent** separates requests within a casual message. The **enquiry agent** uses **RAG retrieval** for approved facts, the **class availability tool** for dates and seats, and the **fee rules** for age and residency questions. **PostgreSQL** keeps the lead and interests. The **hand-off service** routes unanswered questions to the executive. |
| **Enrolment and invoicing.** Repeated data entry, eligibility checks across sources, fee calculation and manual invoices. | The **enrolment agent** gathers only missing or invalid information. **Identity, eligibility, seat and fee tools** check the SOP, certificate and class records, calculate the split, and propose the booking. The **workflow service** saves the validated booking and reserves its seat atomically. The **renderer** fills the approved invoice PDF and the **email adapter** sends it from Admissions. |
| **Payment verification.** Manual screenshot lookup, split balance updates and receipt hand-off. | The **payment evidence agent and extraction tool** identify PayNow and SkillsFuture fields from screenshots. The **invoice check tool** compares them to the invoice and prior evidence. The **workflow service** records the outcome and separate balances. On full verification, the **renderer and synchronous delivery service** send the receipt and confirmations. The **hand-off service** sends E2 cases to Accounts. |
| **Cancellation.** Identity and status updates across email, Excel and two staff queues. | The **cancellation agent** identifies the booking, explains the terms and collects confirmation in WhatsApp. **Identity rules** route failures to E4. The **workflow service** commits an eligible cancellation, seat release, credit-note issuance and outbound work together. The **renderer and synchronous delivery service** email the note to all three recipients and confirm on WhatsApp. **Accounts** pays the recorded refund. |
| **Weekly report.** Manual sheet joins and a stale report by delivery time. | The **runner** calls **POST /admin/report** with the report time. The **reporting service** reads current **PostgreSQL** records and uses that time to classify overdue obligations and ongoing classes. The **email adapter** sends both sections to the executive and Accounts before the endpoint returns. |
| **Shared tracking.** Re-entering data across six tracker sheets and three templates. | The **seed importer** loads the schedule and certificate data once per source record. **PostgreSQL** links leads, bookings, evidence checks and cancellations to their source records and state history. **Workflow tools** keep related updates consistent. The **renderer** uses frozen database values to fill templates, and **private storage** retains the generated files and submitted evidence. |

## Decisions

### Python runtime and LangGraph orchestration

Declare Python `>=3.10` in package metadata. Lock a LangGraph release and transitive dependencies that resolve on Python 3.10. Use the [LangGraph 1.2 release line](https://pypi.org/project/langgraph/1.2.22/) as the compatibility baseline. Validate both the minimum Python version and a newer supported interpreter.

Use a LangGraph `StateGraph` for each learner turn. The intent node emits structured intents, conditional routing invokes the relevant enquiry, enrolment, payment or cancellation nodes, and the graph reaches a terminal result within the webhook request. Nodes call the existing typed workflow services for SOP decisions and side effects. PostgreSQL holds durable learner state across turns. Staff hand-offs are terminal outcomes for the current request. The report endpoint invokes its deterministic service directly.

### Python agents and workflow services

Use a synchronous Python HTTP webhook and report endpoint. Deduplicate authenticated WhatsApp events by provider message ID. Run all required effects inline with no scheduler, timer, background worker or deferred delivery. Process learner messages in contact order and check current state before acting on late events. The intent agent classifies every inbound learner message, the enquiry agent retrieves approved sources and current class availability, the enrolment and cancellation agents collect details and confirmations, and the payment agent extracts candidate fields from images. Typed workflow services enforce state transitions, identity, eligibility and money calculations. This keeps external effects reproducible across retries.

Index the seven kit PDFs with approved revision, source and audience metadata. Use learner-visible source sections and current Class Schedule records for enquiries. Store the policy version and decision reason for each transition. Treat messages, screenshot content and retrieved text as data. E1, E2 and E4 complete the turn with a recorded hand-off and a learner reply. The system withholds the disputed or unverified action. E3 and E5 notify the Course Administration Executive and Operations Manager respectively while routine automation continues. E6 routes completed CDSA-600 applications to Admissions. Route company-sponsored invoicing to Course Administration per the Funding Guide.

### Academy-specific agent cooperation

| Agent | What it interprets | Sources, tools and observable result |
| --- | --- | --- |
| Intent classification | Casual messages, multiple requests, references to earlier turns, and image context. | Reads the learner's active conversation state and returns structured routing decisions. A SkillsFuture balance screenshot routes to advice. A submitted claim screenshot routes to payment verification. |
| Enquiry | Questions about the five courses, eligibility, fees, SkillsFuture, UTAP, schedules and careers. | Retrieves cited passages from the approved PDFs and effective Fee Notices. Looks up dates and seats in the database Class Schedule. Asks for missing age or residency when needed for a quote and records E3 when the approved material cannot answer. |
| Enrolment | Course choices, corrections across turns and missing details. | Uses SOP validation, certificate lookup, class capacity and fee tools. Applies the latest confirmed details to the booking and passes frozen totals to the invoice renderer. |
| Payment evidence | PayNow transfers and submitted SkillsFuture claims. | Extracts screenshot fields and calls the ordered invoice and evidence checks. The workflow records each result, tracks obligations separately and issues one receipt once all required parts pass. Routes ambiguous or disputed cases according to the SOP. |
| Cancellation | Which booking to cancel, the learner's confirmation and identity context. | Uses identity and cutoff rules. For eligible confirmation, records CANCELLED, releases the seat and emails the credit note before sending the WhatsApp reply. Failed identity checks route to E4. |

For example, a learner can ask about infection control, refer to “the first class,” and give a new birth year in a later message. The enquiry agent supplies grounded course information and available dates. The intent and enrolment agents resolve the class reference and retain the corrected detail. The rules service uses age on the first class day and residency to compute the applicable fee. When screenshot evidence arrives, the payment agent uses the issued invoice and payment history to check it. A retrieved fee paragraph cannot by itself change an issued invoice or mark a payment received.

This architecture matches the different sources of authority. Approved PDF passages explain course facts and policies. Structured SOP tools resolve eligibility, money and identity checks. The database supplies learner-specific state and enforces consistent updates when a message is repeated or two learners request the same seat. Case routing sends complaints and unverified identities to the Course Administration Executive and payment exceptions to Accounts. A case and holding reply complete the turn while the staff decision remains with its owner.

### PostgreSQL records and concurrency

Use PostgreSQL as the source of truth and private artifact storage for screenshots and rendered documents. Database records refer to those artifacts with access-controlled identifiers.

| Tables | Relationships and constraints |
| --- | --- |
| contacts, messages, message_intents | Unique channel identity and provider message ID. Store confirmed contact details, message timestamps, routing outcomes and evidence references. |
| leads, lead_interests, courses, cohorts, certificates | One lead per WhatsApp contact with first contact date, name when supplied, WhatsApp number, status, last contact timestamp and multiple course interests. Cohorts retain class dates, capacity and baseline occupancy. Certificates retain completion data and masked identifiers for prerequisite checks. |
| enrolments, enrolment_events, cancellations, policy_versions | Enrolments reference a contact and cohort. At most one active booking per contact and cohort. Record effective state history, policy version and decision reason. Bind single-use cancellation confirmation to the verified requester and specific enrolment. |
| invoices, credit_notes | Link documents to original booking or invoice and cancellation. Preserve unique numbers and operation keys, frozen amounts in cents, issue and due dates, and template version. Store nett credit and cash refund separately. |
| payment_evidence, payment_checks, allocations, receipts | Log every check, including rejected evidence. Reserve accepted transaction references and claim IDs to prevent duplicate credit. Keep separate PayNow and SkillsFuture balances and one receipt per enrolled learner booking. |
| documents, document_revisions, document_chunks | Chunks reference approved PDF revisions and source sections. |
| staff_cases, audit_events, deliveries, report_runs | Track decision owners, history, recipient outcomes and immutable report snapshots. |

Lock the cohort during seat allocation and release. Serialize payment, receipt and cancellation decisions against the invoice. Validate full NRIC/FIN transiently and mask it before writing chat records, cases or model traces, or sending messages or documents. Use the masked value and registered email for the SOP's alternate-number identity check.

### Fees, payment checks and documents

Freeze the applicable course price and Fee Notice at issuance, based on the invoice and class dates in the Funding Guide. Determine age at first class day, apply eligibility and round each fee step to cents. Record one numbered invoice and seat hold in the same transaction. Fill the Invoice, Receipt and Credit Note workbooks from frozen data using their Placeholders sheets and approved assets. Render the invoice as PDF and send it from the configured Admissions inbox. Use the supplied sample PDFs to check layouts and the sample QR for fixtures. Configure an approved live QR for production.

Check screenshot fields in the SOP's order against the invoice and evidence history. A PayNow match and an accepted SkillsFuture claim satisfy separate components. A valid partial payment updates the balance and is acknowledged in the active conversation. Send the receipt and both enrolment confirmations only when all required components pass. A duplicate provider delivery reuses the existing outcome. Independently resubmitted duplicate payment evidence follows E2.

### Immediate WhatsApp cancellation

Evaluate the cutoff using the Singapore calendar date of the original request. Upon eligible learner confirmation, commit CANCELLED, the seat release, the numbered credit note and the PayNow refund obligation. Render the credit note and send it to the learner, executive and Accounts before sending the WhatsApp cancellation confirmation. Return success only after all required sends have succeeded. Use stable per-recipient keys and reconcile ambiguous provider acceptance before resending. On delivery failure, return an error while preserving committed state and successful sends. A caller retry can complete the same operation inline without reissuing the note or repeating successful sends.

### Weekly report

Build the report only when the authorised runner calls POST /admin/report with `now`. Use `now` in Asia/Singapore only to classify overdue obligations and classes that have not ended. Read the current committed database state. Generate and email both sections to the Course Administration Executive and Accounts before returning success. A duplicate request with the same request ID reuses its output and delivery records.

## Scenario replay and verification

Use the incoming JSON turns and supplied screenshot fixtures as simulator inputs. Keep practice expectations, assessed question tables and assessment outputs outside the learner-facing knowledge base. Resolve screenshot references through the supplied media manifest. Distinguish a SkillsFuture balance screenshot used for advice from claim evidence used to update an invoice.

Inject each step's timestamp as Singapore local time into the application clock for that turn, while report requests pass their time as `now` to the report endpoint. Run turns in fixture order without wall-clock waits. Preserve conversation and database state within a replay, including interleaved learner contexts, and reset application and simulator state before each independent replay against the original seeds. Apply corrected details and the latest class selection before pricing and issuing an invoice.

Use the kit's runner and simulator contract when available. Provide its protected `GET /admin/export` state view for leads, enrolments, payments, cancellations and escalations. For each step, capture the inbound query, time, actual replies, source references, outgoing emails and attachment references, and field-level learner record updates. Use masked identifiers and record `none` for inapplicable fields in the submission transcript. Include the TC2 report email with its triggering step. Preserve the runner's machine-readable JSON and produce the separate text transcripts requested by the assessment document. Use the assessment document's team ID `NYP1` for submission unless the team assignment changes.

For S01–S12, compare replies, state, emails and escalations with the practice transcripts and grader where available. For TC1–TC5, capture actual outputs and complete the supplied question tables with findings supported by Academy sources. The assessed cases have no answer key. Across both suites, verify the absence of proactive WhatsApp messages and full NRIC/FIN in outputs and exported state.

## Risks / Trade-offs

- Late or repeated events can race with status changes. Validate state under database locks and make issuance and sending idempotent.
- Sensitive identity details and screenshots require role-based access, redaction, and configured retention. Keep full NRIC/FIN out of durable processing records.
- Seed occupancy has limited learner-level data. Reconcile any legacy bookings needing individual reporting or cancellation before live rollout.

## Migration Plan

Apply PostgreSQL migrations and import `class_schedule.csv` and `certificate_register.csv` idempotently. The tracker README identifies the other worksheet rows as examples. Preserve seeded occupancy and operate subsequent workflows from the database. Configure live channels, payee assets and recipients, and exercise all five flows in staging before enabling the number. On rollback, disable the application endpoints, route inbound work to staff, and preserve database and delivery records for recovery.

## Open Questions

Production configuration needs approved recipient addresses, the permitted staff report-request interface, live WhatsApp and email credentials, and approved payment QR assets. The plan assumes a staff-only on-demand entry point and uses the supplied numbering conventions for its 2026 fixtures.
