# Course billing

## Purpose

Keep auditable billing records and deliver financial documents throughout the learner's enrolment and cancellation.

## ADDED Requirements

### Requirement: Calculate and issue the Academy invoice
The system SHALL use the catalogue, Funding Guide and effective Fee Notices to calculate list fee, 9% GST on the full list fee, applicable SSG funding, nett fee, eligible SkillsFuture Credit (SFC) and remaining PayNow amount. It SHALL round each amount to cents and cap SFC at the nett fee.

#### Scenario: Details and payment mode complete
- **WHEN** validated details, class and payment mode are complete for an eligible booking
- **THEN** the system issues the next INV-2026-xxxx for this kit from the Academy Invoice template, holds the seat, sets INVOICED and CONVERTED, renders a PDF, emails it to the learner from the Admissions inbox, and confirms amounts and due date on WhatsApp
- **AND** both components are due at the earlier of invoice date plus five days and class start minus seven days

#### Scenario: Ineligible or undecided SFC
- **WHEN** the learner cannot use SFC or has not chosen a payment mode
- **THEN** the system explains the applicable rules and waits for the learner to confirm a valid payment mode before issuing the invoice

### Requirement: Check both screenshot types against the invoice
The system SHALL record every PayNow transfer and SFC claim screenshot check with the related invoice when known, extracted reference, amount, date and SOP outcome. It SHALL compare screenshots to the invoice and recorded payment history using the ordered SOP §8 checks on evidence received via WhatsApp.

#### Scenario: PayNow validation
- **WHEN** a PayNow screenshot is submitted
- **THEN** the system checks completed status, Academy UEN 209912345K, unique reference and transfer date on or after invoice issuance, then the remaining PayNow amount, in that order

#### Scenario: SkillsFuture validation
- **WHEN** an SFC screenshot is submitted
- **THEN** the system checks course reference and class dates, invoice SFC amount, and a claim status of Pending or Approved, in that order

#### Scenario: Evidence needs correction or staff review
- **WHEN** the result is unreadable, not completed, class mismatch or SFC amount mismatch
- **THEN** the system explains the problem and requests corrected evidence in the active conversation
- **WHEN** PayNow shows a wrong payee, overpayment, or duplicate or pre-invoice transfer
- **THEN** the system records and routes E2 to Accounts and sends a holding reply within the same turn without applying the disputed payment

### Requirement: Confirm enrolment and issue one receipt
The system SHALL record valid partial PayNow and separately matched SFC, keep PARTIALLY_PAID while a required component remains, and avoid payment reminders. It SHALL issue one templated receipt after every required component passes.

#### Scenario: Partial payment
- **WHEN** the learner submits valid evidence for part of the amount or one required component
- **THEN** the system records it and replies with the remaining obligation and due date in the active conversation

#### Scenario: All components pass
- **WHEN** every required component has passed
- **THEN** the system sets ENROLLED, emails the templated receipt to the learner with a copy to Accounts, emails enrolment confirmation and Joining Instructions to the learner, and confirms on WhatsApp

### Requirement: Issue and distribute the cancellation credit note
The system SHALL issue one numbered credit note from the Academy template against the original invoice on eligible cancellation confirmation. It SHALL use the invoice nett fee as the credit amount and verified PayNow received as the refund amount. It SHALL email the document to the learner, Course Administration Executive and Accounts before sending the WhatsApp cancellation confirmation.

#### Scenario: Credit differs from cash refund
- **WHEN** the invoice nett fee is S$654 and verified PayNow receipts total S$154
- **THEN** the credit note is S$654 and the Accounts refund obligation is S$154

#### Scenario: One delivery needs a retry
- **WHEN** automated credit-note email fails for one recipient
- **THEN** the system returns a delivery error without sending the success reply, preserving the cancellation and successful deliveries. A caller retry sends the same document only to recipients still missing delivery
