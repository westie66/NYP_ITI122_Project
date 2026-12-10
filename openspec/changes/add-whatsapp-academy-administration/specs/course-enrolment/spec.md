# Course enrolment

## Purpose

Track learner interest by course and apply the Academy's approved enrolment and cancellation SOP throughout the learner lifecycle.

## ADDED Requirements

### Requirement: Maintain course leads
The system SHALL record every new WhatsApp contact as a NEW lead, move it to ENGAGED after the first reply, retain first and last contact timestamps, name when supplied, WhatsApp number and all known course interests, and record conversion when an invoice is issued or an application is submitted.

#### Scenario: Returning contact
- **WHEN** a learner writes again about an existing or different course
- **THEN** the system refreshes the existing lead's last contact timestamp and captures any additional interest without creating a duplicate contact lead

### Requirement: Collect and validate learner details
The system SHALL collect the SOP §6.1 fields and request only missing or invalid information. It SHALL validate NRIC/FIN using SOP Appendix C and persist and display only the masked form. The WhatsApp number SHALL serve as the mobile fallback.

#### Scenario: Invalid identity number
- **WHEN** NRIC/FIN checksum validation fails
- **THEN** the system requests re-entry without echoing the number

#### Scenario: Returning learner with details on file
- **WHEN** the learner requests a new booking from the same number
- **THEN** the system reuses valid details and confirms the course, class, and payment mode

### Requirement: Enforce eligibility and class availability
The system SHALL use age on the first class day, catalogue entry criteria, self-declarations and the Certificate Register where applicable. It SHALL offer bookable classes from 60 days before start through 23:59 Singapore time seven days before start, subject to capacity.

#### Scenario: CSA-220 prerequisite or unavailable class
- **WHEN** DA-101 completion is missing for CSA-220, or the requested class is outside the booking window or full
- **THEN** the system explains the reason and offers suitable eligible alternatives when available

#### Scenario: Concurrent final seat
- **WHEN** two eligible learners attempt to book the last seat
- **THEN** only one is invoiced and holds the seat

#### Scenario: CDSA-600 application
- **WHEN** an eligible Singapore Citizen or Permanent Resident completes a CDSA-600 application
- **THEN** the system records APPLICATION_SUBMITTED and CONVERTED, routes E6 to Admissions, and issues no invoice

### Requirement: Cancel eligible enrolments immediately on WhatsApp
The system SHALL identify the enrolment, verify the requester, explain the cancellation terms, and ask for explicit confirmation. For an eligible request dated before the first class day, confirmation SHALL immediately set CANCELLED, release the seat, issue and email the credit note, then send the WhatsApp confirmation, all within the same webhook request.

#### Scenario: Identify a requester on another number
- **WHEN** the request arrives from an unregistered WhatsApp number
- **THEN** the system requires both the registered email and last four NRIC/FIN characters to match before disclosing enrolment details, and routes a failed check to E4

#### Scenario: Eligible cancellation
- **WHEN** the learner confirms a request made before the first class day
- **THEN** the system records an Accounts refund obligation for the full verified PayNow amount and tells the learner to cancel any SkillsFuture claim on MySkillsFuture

#### Scenario: First day, decline, or class change
- **WHEN** the learner requests cancellation on or after the first day
- **THEN** the system explains that cancellation and refund are unavailable and leaves the booking intact
- **WHEN** the learner declines confirmation
- **THEN** the system leaves the booking intact
- **WHEN** the learner requests a different class
- **THEN** the system explains that a class change requires an eligible cancellation and a separate enrolment
