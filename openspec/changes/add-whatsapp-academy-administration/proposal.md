# Proposal

## Background

Cendana Academy of Dental Care is the training arm of a group of dental clinics in Singapore. It offers five courses for dental assistants, clinic staff and career switchers. They range from its most popular course, the two-day Basic Certificate in Dental Assisting, to a 20-week part-time certificate. Most enquiries start with Facebook or Instagram advertisements that open a WhatsApp chat with the Academy.

One Course Administration Executive (SH2) handles administration using WhatsApp, the Admissions inbox, Academy PDFs, the Excel Enrolment Tracker, and Excel templates for invoices, receipts and credit notes. The workbook serves as the booking and payment register. The Academy has no separate booking or accounting system.

## Why

Campaign enquiries can exceed what one executive can handle, and messages received at night wait until morning. Each enrolment requires collecting SOP details, entering them in Excel and preparing an invoice. The executive checks emailed PayNow and SkillsFuture screenshots against the tracker and asks Accounts (SH4) to prepare receipts and cancellation credit notes. The Monday report requires another manual pass over the workbook.

Repeated lookups and data entry create opportunities for errors in fees, due dates and refunds. These errors can cost the Academy money and undermine learner trust. The proposed workflow uses the approved SOP and templates to complete routine work in the WhatsApp turn and records exceptions for the responsible staff.

## Current pain points

| Process | Manual pain point | Planned response |
| --- | --- | --- |
| Enquiry and lead capture | Messages queue overnight. Casual, multi-part questions require searching several PDFs and checking the class sheet. Personalised fees require age and residency. Every lead is typed into Excel. | Classify and answer each question around the clock from approved material, query current class availability, ask for missing quote inputs, route unanswered items, and capture every contact and interest automatically. |
| Enrolment and invoicing | Staff collect missing details across chat turns, check identity, eligibility and seats across multiple sources, calculate fees, and copy the results into a tracker row and invoice template. | Retain validated details, enforce the SOP and seat rules, calculate the fee, and generate and email the approved invoice PDF from the same database record. |
| Payment verification | Staff open screenshots across inboxes, locate invoices, check references and split payments, and update two sheets. Fully paid enrolments require a separate receipt handoff to Accounts. | Process learner evidence in WhatsApp, record each check and separate balances, issue the receipt when both applicable parts pass, and route payment exceptions to Accounts. |
| Cancellation | Email identity checks, manual seat and status updates, and handoffs between two staff members delay the credit note and learner confirmation. | Verify and confirm on WhatsApp, then immediately cancel, release the seat, issue the credit note and email all three recipients. Accounts retains the cash refund. |
| Weekly report | Staff manually cross-check two sheets on Monday morning. The report can be out of date by the time it reaches Accounts. | Generate both sections when the runner requests the report and email the executive and Accounts before returning. The executive handles any overdue follow-up. |
| Shared tracking | The workbook doubles as a register and a source for three documents. Re-entering values across sheets and templates creates opportunities for inconsistent records. | Replace all six tracker sheets with linked database records, load the two approved CSV seeds, and render documents from saved values using the existing templates. |

## What Changes

- Run a Python 3.10+ multi-agent WhatsApp service orchestrated with LangGraph around the clock. Finish each turn's records, documents, emails and reply before the webhook returns success. Classify every inbound message, answer from approved Academy sources, record every new WhatsApp contact and course interest, and hand unanswered questions to a colleague. Lead outreach and payment reminders are disabled.
- Collect and validate learner details, check class availability and eligibility, calculate fees, and issue the Academy's invoice template by email with a WhatsApp confirmation.
- Check PayNow and SkillsFuture Credit screenshots against the invoice and prior evidence under SOP v3.0. After all required components pass, send the templated receipt and enrolment confirmation with Joining Instructions.
- Explain cancellation terms on WhatsApp. On eligible learner confirmation, cancel immediately, release the seat, issue the templated credit note, and email the learner, Course Administration Executive and Accounts automatically. Accounts pays the full PayNow amount received for eligible cancellations.
- Generate the database-backed weekly report synchronously on `POST /admin/report` using the supplied `now` for overdue and ongoing classifications. Email the Course Administration Executive and Accounts before returning.
- Replace the Excel tracker with a database. Route unresolved decisions to the designated staff role.

## Why use cooperating agents

A single WhatsApp message can ask about SkillsFuture funding, refer to a class mentioned earlier, and provide missing enrolment details. An intent classification agent identifies each request and routes it in context. An enquiry agent retrieves the approved course and policy passages and checks class availability. The enrolment, payment and cancellation agents handle their respective conversations and pass validated inputs to workflow services. The services apply the SOP, update records, and issue documents within the same request.

This division handles the Academy's two kinds of work. RAG gives learners current, cited answers about courses, fees, funding and careers. PostgreSQL tracks what has actually happened to a particular lead, booking, invoice or refund obligation. Approved workflow rules use those records to calculate amounts and decide whether a seat can be booked, a receipt can be issued, or a cancellation can proceed. Staff handle judgments the SOP cannot resolve, such as complaints, disputed payments and unverified identities.

## Capabilities

### New Capabilities

- `whatsapp-enquiries` for message intake, intent classification, document-grounded answers, and handoff.
- `course-enrolment` for lead records, SOP-driven enrolment, and cancellation processing.
- `course-billing` for invoices, payment verification, receipts, and credit notes.
- `academy-reporting` for request-driven reporting from enrolment and billing records.

### Modified Capabilities

## Impact

This introduces a Python service and database, a WhatsApp Business integration, document indexing and model services, email delivery, and the Academy's supplied PDFs, templates and CSV seeds. Academy staff supply deployment credentials, recipient addresses and any approved source updates before rollout.
