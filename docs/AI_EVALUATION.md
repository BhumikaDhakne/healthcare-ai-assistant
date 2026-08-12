# AI Evaluation & Failure Modes

## 1. Evaluation Approach

The Healthcare Operations AI Copilot is evaluated across multiple implementation layers rather than through a formal LLM benchmark:

- **RAG grounding:** The implementation supplies retrieved local SOP context to the AI prompt; controlled tests verify retrieval-result handling and error paths, not retrieval quality or model-grounding quality across live runs.
- **Structured AI response validation:** `AIResponse` and `AutomationAction` constrain the response shape and supported automation action names.
- **Action Engine compatibility:** prompt-supported action names are checked against the registered executor set.
- **Action execution results:** each attempted action produces an action result; failures are explicit.
- **Persistence:** processed events retain both AI-requested `automation_actions` and actual `action_results` in JSON storage.
- **Auditability:** action results are written to the audit-log repository where audit persistence succeeds.
- **Manual healthcare scenarios:** Manual verification of representative lab, medicine-delivery, and cashless appointment scenarios has been reported, but is not independently evidenced by repository test artifacts.

This is an operations-assistance MVP. It is not a production clinical decision-making system and does not provide medical advice.

## 2. Representative Healthcare Scenarios

### Diagnostics: Phlebotomist Not Arrived

- **Scenario:** a scheduled home sample collection passes without the phlebotomist arriving.
- **Relevant SOP domain:** diagnostics/laboratory operations.
- **Expected type of operational response:** grounded operational follow-up, such as verification, laboratory coordination, status/ETA follow-up, and communication with the user when supported by SOP context.
- **What was observed:** the scenario appears in persisted operational-event examples. Automated Ask Ops Copilot tests also use the related lab SOP section as controlled retrieval data. Manual verification has been reported, but is not independently evidenced by repository test artifacts.
- **Limitations:** this does not prove every diagnostic variation, RAG ranking outcome, or repeated model response is consistent.

### Medicine: Medicine Not Delivered

- **Scenario:** a user has not received an expected medicine delivery.
- **Relevant SOP domain:** medicine/pharmacy and partner coordination operations.
- **Expected type of operational response:** grounded delivery-status and partner-coordination follow-up, with escalation and automation limited to what the available SOP and supported action set justify.
- **What was observed:** the scenario appears in persisted operational-event examples. Automated Ask Ops Copilot tests use the medicine SOP as controlled retrieval data. Manual verification has been reported, but is not independently evidenced by repository test artifacts.
- **Limitations:** the validation does not establish coverage for every medicine, delivery, stock, or partner exception.

### Cashless Appointment: Doctor Availability / Requested Doctor Unavailable

- **Scenario:** the requested doctor is unavailable for a cashless appointment.
- **Relevant SOP domain:** cashless appointment operations.
- **Expected type of operational response:** grounded appointment/provider coordination guidance based on retrieved SOP content.
- **What was observed:** automated Ask Ops Copilot tests use the cashless appointment SOP as controlled retrieval data. Manual verification has been reported, but is not independently evidenced by repository test artifacts.
- **Limitations:** no formal expected-label benchmark has been created for owner, priority, wording, or all possible appointment variants.

## 3. Failure Modes Identified

### FM-001 — AI Action / Action Engine Contract Mismatch

The original system prompt advertised `ASSIGN_OWNER_TEAM`, `UPDATE_CASE`, and `CLOSE_CASE`, but `ACTION_REGISTRY` had no executors for them. This created a mismatch between an AI-authorized instruction and executable MVP capability.

The mismatch was discovered during a backend architecture audit of the prompt, registry, Action Engine, persistence, and tests. The prompt now advertises only `CREATE_INCIDENT`, `CREATE_TICKET`, `NOTIFY_OWNER_TEAM`, `SEND_EMAIL`, and `ESCALATE_CASE`. An automated test extracts the prompt action list and compares it with the registry names.

### FM-002 — Unsupported Action Handling

Previously, an unregistered action was printed as having no executor and omitted from results. It could therefore be silently skipped.

The Action Engine now creates an explicit `FAILED` action result with an unsupported-action message and attempts to audit it. A defensive test verifies this behavior even though schema validation prevents unsupported action names in normal AI responses.

### FM-003 — Executor Failure

An unexpected executor exception is now caught inside `ActionEngine`. It becomes an explicit failed action result, is audited where possible, does not stop later actions, and does not prevent the operational event from being persisted. Automated tests cover the exception plus subsequent-action path.

### FM-004 — RAG Failure

RAG initialization and retrieval failures are converted into the existing controlled `AIServiceError` mechanism. `POST /operational-events` consequently uses its existing controlled 503 behavior rather than exposing an uncontrolled traceback. Automated tests cover service-level and endpoint-level retrieval failure paths.

### FM-005 — AI Response Validation

`AutomationAction.action` is constrained by the Pydantic schema to the five supported action names. An automated test verifies an unsupported name is rejected. Other model-generated fields remain broadly typed where the project does not already provide a clear fixed domain.

### FM-006 — Audit / Event Persistence Consistency Limitation

Audit-write failures remain non-fatal. As a result, an event can retain an action result while the corresponding audit log is absent if audit persistence fails. This is a known MVP consistency limitation.

### FM-007 — Simulated Action Executors

Ticket, incident, notification, and escalation execution are intentionally simulated for the MVP. They return structured results but do not invoke real hospital, CRM, ticketing, or notification systems. The email executor attempts SMTP delivery, but it is not verified as a production-grade external integration.

### FM-008 — Duplicate Event IDs

JSON event persistence is append-oriented. Repeated `event_id` submissions can create duplicate records. This is an identified MVP limitation, not a resolved production feature.

### FM-009 — AI Consistency Evaluation Gap

A formal repeatability or consistency benchmark across semantically similar scenarios has **not** been implemented. The project does not claim that repeated runs will produce identical analyses, recommendations, or wording.

## 4. Critical vs Non-Critical AI Failure

For this operations-assistance application, higher-risk failures include:

- incorrect operational ownership;
- incorrect escalation behavior;
- an unsupported operational action;
- hallucinated SOP guidance; and
- claiming an action was executed when it was not.

Lower-risk differences include wording, summary phrasing, and presentation details, provided the structured response remains grounded and operationally appropriate. These categories describe operational workflow risk, not clinical diagnosis, treatment, or medical decision-making.

## 5. Current Mitigations

- RAG grounding with local operational SOP content.
- Structured Pydantic AI-response validation.
- A supported-action registry and prompt/registry alignment test.
- Action Engine validation and defensive unsupported-action handling.
- Explicit action results for success and failure.
- Audit logging for attempted actions where audit persistence succeeds.
- JSON persistence of AI response and action results.
- Controlled RAG/AI service error handling.
- Regression tests for API, persistence, Action Engine, RAG/knowledge, dashboard, and error paths.

## 6. Remaining Evaluation Work

- Create a formal evaluation dataset.
- Add repeated-run consistency testing.
- Broaden representative scenario coverage.
- Move from local JSON persistence to production-grade database persistence.
- Replace simulated actions with real external integrations when the product scope permits.
- Provide stronger transactional guarantees between action results and audit persistence.
