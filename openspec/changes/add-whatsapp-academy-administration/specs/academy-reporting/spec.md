# Academy reporting

## Purpose

Give authorised Academy recipients a weekly snapshot of unpaid invoices and course cohorts in progress.

## ADDED Requirements

### Requirement: Generate and email the operational report
The system SHALL build the report from current committed database records when the authorised runner calls POST /admin/report. The supplied now SHALL determine only overdue status and which classes are ongoing, in Singapore time. The system SHALL email both staff recipients with a subject beginning Weekly Report before returning success.

#### Scenario: Outstanding payments section
- **WHEN** the report runs
- **THEN** Part A lists each INVOICED or PARTIALLY_PAID enrolment with invoice number, learner, course and class, outstanding PayNow and SFC separately, due date, and OVERDUE if the due date has passed

#### Scenario: Ongoing courses section
- **WHEN** a class has not ended on the report date and has at least one INVOICED, PARTIALLY_PAID or ENROLLED learner
- **THEN** Part B includes the class, dates, capacity, seats taken and left, and fully paid and not fully paid learner counts, including classes that have yet to start

#### Scenario: Empty or retried report
- **WHEN** a section has no rows
- **THEN** the report marks it empty
- **WHEN** the caller retries a report request with the same request ID
- **THEN** the same report time and output are reused and only undelivered recipients are retried

#### Scenario: Overdue invoice
- **WHEN** an invoice appears as overdue
- **THEN** the application reports it to the two internal recipients and leaves any follow-up with the executive. Learners receive no automated reminders

#### Scenario: A report time passes without a request
- **WHEN** Monday at 09:00 passes without a report request
- **THEN** the system sends no report until the runner calls the endpoint
