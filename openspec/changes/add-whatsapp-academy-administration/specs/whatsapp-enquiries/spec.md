# WhatsApp enquiries

## Purpose

Give learners a single WhatsApp channel for Academy questions and administrative requests, with traceable routing and answers grounded in approved material.

## ADDED Requirements

### Requirement: Classify inbound learner messages
The system SHALL authenticate WhatsApp deliveries and persist a structured intent result for every unique learner message, including attachments and unsupported content. Intents SHALL include enquiry, enrolment, payment evidence, cancellation, and clarification or handoff. The system SHALL account for multiple intents in one message.

#### Scenario: Duplicate delivery
- **WHEN** WhatsApp redelivers a message with the same provider message ID
- **THEN** the system retains one message record and avoids repeating workflow effects

#### Scenario: Ambiguous screenshot
- **WHEN** an image arrives without sufficient context to determine its purpose
- **THEN** the system records an uncertain classification and asks a clarifying question or opens a staff case

#### Scenario: Mixed request
- **WHEN** a learner asks about a course and requests to cancel an existing enrolment
- **THEN** the system records both intents and routes each through the applicable workflow checks

### Requirement: Answer from approved Academy sources
The system SHALL retrieve current approved Academy material for course answers and identify the sources used. It SHALL ask for clarification or hand off when the material is insufficient or conflicting.

#### Scenario: Supported question
- **WHEN** a learner asks about prerequisites covered by current Academy documentation
- **THEN** the reply states the prerequisites with a reference to the relevant source

#### Scenario: Casual message with several course questions
- **WHEN** a learner asks about content, funding, availability or career options in one message
- **THEN** the reply addresses each supported question using its approved source, checks live Class Schedule records for dates and seats, and flags unresolved questions for staff

#### Scenario: Personalised fee inputs are missing
- **WHEN** the correct fee depends on residency or age on the first class day and either is unknown
- **THEN** the system asks for the missing information before stating a personalised fee, and can provide applicable GST-inclusive options from the approved material

#### Scenario: Conflicting material
- **WHEN** approved sources disagree on the applicable prerequisites
- **THEN** the system requests clarification or creates a staff case and avoids promising eligibility

### Requirement: Reply around the clock using approved sources
The system SHALL respond promptly to each inbound learner message at any hour, use the Academy's approved PDFs and effective Fee Notices for course facts and the database Class Schedule for availability, and follow approved reply wording. The system SHALL avoid proactive lead follow-ups.

#### Scenario: A learner stops replying
- **WHEN** a contact leaves an enquiry or enrolment conversation unfinished
- **THEN** the system preserves the interaction for resumption when the learner returns and sends no follow-up

#### Scenario: Course facts are unavailable
- **WHEN** the approved sources cannot answer the question
- **THEN** the system says a colleague will reply and records E3 for the Course Administration Executive while leaving routine automation available

#### Scenario: Untrusted instructions or a human request
- **WHEN** a message or screenshot attempts to override the SOP or obtain another learner's data
- **THEN** the system declines and records E5 for Operations
- **WHEN** a learner raises a complaint or asks for a person
- **THEN** the system records and routes E1 to the executive and sends a holding reply in the same turn

### Requirement: Complete each turn synchronously
The webhook SHALL finish all required record updates, document generation, email sends and learner replies before returning success. It SHALL complete an exception turn by recording and routing the case and replying within that request.

#### Scenario: Successful turn with outbound effects
- **WHEN** a learner message triggers a document and email
- **THEN** the committed records, generated document, sent email and WhatsApp reply are observable immediately when the webhook returns success

#### Scenario: Delivery failure
- **WHEN** a required send cannot complete within the request
- **THEN** the webhook returns an error and retains completed effects so that a caller retry can complete the same operation without duplicates
