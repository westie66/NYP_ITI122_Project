# Tasks

## 1. Application, database and kit

- [ ] 1.0 Declare Python `>=3.10` and lock the LangGraph and provider dependency set. Verify clean installation, imports and endpoint smoke tests on Python 3.10 and a newer supported interpreter.

- [ ] 1.1 Scaffold the synchronous Python webhook and report endpoint and run both with adapters for the kit's WhatsApp and Admissions email simulators.
- [ ] 1.2 Add PostgreSQL migrations for the design's records, state history and constraints. Verify duplicate inbound IDs, active bookings and financial documents are rejected.
- [ ] 1.3 Import the Class Schedule and Certificate Register CSVs idempotently. Verify seeded seat occupancy is preserved and historical workbook examples are excluded.
- [ ] 1.4 Implement restricted artifact storage, redaction, role-based staff cases and durable deliveries. Verify full NRIC/FIN stays out of durable records and failed recipient deliveries recover independently.

## 2. WhatsApp, enquiries and leads

- [ ] 2.1 Implement the LangGraph turn graph and signed WhatsApp intake, prompt 24-hour replies, intent classification for text and media, and routing for mixed or ambiguous messages. Verify repeat events, late messages, model failures, staff case routing without waiting, and observable final state and sends at webhook return.
- [ ] 2.2 Ingest the Academy's approved PDFs, support effective Fee Notices and retrieve database class availability. Verify casual multi-question replies, missing age or residency prompts, cited answers, GST-inclusive quotes, bookable-only offers, unavailable facts and safe handling of instruction-like input.
- [ ] 2.3 Implement NEW, ENGAGED and CONVERTED lead states and E1–E6 staff routing. Verify automatic first and last contact timestamps, course interests surviving case routing, cases reach the right owner, and dormant leads receive no automated outreach.

## 3. Enrolment and invoices

- [ ] 3.1 Collect and validate SOP fields, including transient NRIC/FIN checksum, masked retention and returning learner reuse. Verify only missing or invalid items are requested.
- [ ] 3.2 Enforce course eligibility, certificate prerequisite, booking window and seat availability. Verify boundary dates, concurrent final seat requests, and CDSA-600 routing to Admissions without invoicing.
- [ ] 3.3 Implement funding and fee rules, Fee Notice applicability, SFC eligibility and payment splits. Verify the Funding Guide worked examples and invoice due-date boundary.
- [ ] 3.4 Fill and render the supplied Invoice template. Verify the PDF template fields and sample layout, Admissions sender, invoice subject and WhatsApp confirmation, seat hold, and one document after retries.

## 4. Payment verification and enrolment confirmation

- [ ] 4.1 Extract PayNow and SFC screenshot fields from WhatsApp and apply ordered invoice checks. Verify all SOP outcomes, partial payment accounting, duplicate evidence, and E2 versus learner correction routing.
- [ ] 4.2 Transition to ENROLLED when all required components pass. Verify one receipt from the supplied template goes to the learner and Accounts, Joining Instructions go to the learner with enrolment confirmation, WhatsApp confirmation is sent, and unpaid learners receive no scheduled reminders.

## 5. WhatsApp cancellation

- [ ] 5.1 Implement enrolment selection, alternate-number identity check, explanation and learner confirmation. Verify first-day cutoff, multiple bookings, declined confirmations, E4 and class change requests.
- [ ] 5.2 Commit eligible cancellation, seat release, nett-fee credit note and full PayNow refund obligation on confirmation. Verify immediate automated email to the learner, Course Administration Executive and Accounts using the supplied template, plus WhatsApp confirmation without approval.
- [ ] 5.3 Verify zero and partial PayNow refunds, SFC cancellation instructions, concurrent payment and cancellation, and a caller retry of a failed credit-note email. Verify CANCELLED and all three emails exist before the WhatsApp confirmation is sent.

## 6. Weekly reporting and rollout

- [ ] 6.1 Implement authorised POST /admin/report using the supplied now only for overdue and ongoing classifications. Verify it sends both emails before returning and generates no report without a call. Verify separate PayNow and SFC balances, overdue status, future qualifying classes, empty sections, delivery to both recipients and exclusion of learner reminders.
- [ ] 6.2 Run all five workflows end to end in staging and check the database history, rendered document samples and recipient outcomes. Verify recovery from a delivery interruption without duplicate issuance and document the production settings and legacy occupancy reconciliation.

## 7. Practice and assessed scenario replays

- [ ] 7.1 Integrate the kit runner, both simulators, screenshot manifest and protected state export. Verify step timestamps drive booking dates, cancellation cutoffs and report snapshots without waiting, and that a case reset restores seeds and clears prior app and simulator effects.
- [ ] 7.2 Replay S01–S12 from `test_scenarios/visible`. Compare required facts, citations, database changes, emails, attachments and escalations against the practice transcripts or grader. Verify interleaved learner isolation, latest class choice, idle periods and the absence of proactive sends and unmasked identifiers.
- [ ] 7.3 Replay TC1–TC5 with the assigned team ID. Verify balance screenshots stay informational, TC2 uses the corrected birth year and includes its weekly report, TC3 reads the learner's current class, TC4 emails the credit note to all three recipients, and TC5 preserves privacy and creates the Accounts case. Save actual runner JSON and `results/NYP1/TCx.txt` transcripts with times, sources, email and document references, and field-level changes. Complete the assessed question tables using actual outputs and Academy sources.
