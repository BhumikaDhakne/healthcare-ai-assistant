# Testing

## Testing overview

This MVP uses three distinct forms of verification:

- **Automated backend tests** in `test/`, run with Python's `unittest` runner.
- **Manual verification** of the frontend against the running FastAPI backend.
- **Architectural/code audits** used to inspect contracts, persistence, and reliability risks. An audit is not an executed test.

The automated suite focuses on backend behavior, API response handling, JSON persistence, Action Engine behavior, RAG-backed knowledge access, dashboard derivations, and controlled error paths.

## Automated backend testing

Run the suite with:

```bash
python -m unittest discover -s test -p "test_*.py" -v
```

The current suite contains **27 automated backend tests**. The latest backend hardening verification reported all 27 passing. The following verification commands also passed at that time:

```bash
python -m compileall app test
git diff --check
```

## API testing

Tests use FastAPI's `TestClient` for the existing API surface where applicable:

- `POST /operational-events` persistence and response regression coverage.
- `GET /operational-events` retrieval of persisted records.
- `GET /audit-logs` retrieval, historical compatibility, empty storage, and invalid-record handling.
- `GET /knowledge` response-model and empty/missing catalog behavior.
- `POST /ask` validation and grounded response shape.
- `GET /dashboard` response-model and controlled invalid-storage behavior.

## Persistence testing

The project keeps its MVP JSON persistence approach. Tests use temporary JSON paths to verify that a processed event stores AI output, `automation_actions`, `action_results`, derived status, and `created_at`, and that the event is available through `GET /operational-events`.

Audit persistence tests verify append/read behavior, UTC timestamps and target teams for newly written logs, compatibility with historical records that lack newer metadata, and controlled errors for invalid stored audit records.

## Action Engine testing

Action Engine tests cover:

- alignment between the action names advertised by the system prompt and the registered Action Engine executors;
- a result for each registered action, including the simulated email path;
- rejection of unsupported action names by the Pydantic AI response schema;
- explicit failed and audited results when an unsupported action reaches the engine defensively;
- isolation of an unexpected executor exception so later actions continue; and
- `Analyzed` status when all action results fail.

These are backend contract tests. The ticket, incident, notification, and escalation executors remain simulated MVP integrations.

## RAG / Knowledge testing

Knowledge tests verify discovery and section extraction for the local SOP documents, the `/knowledge` response model, and safe behavior for missing, empty, or unstructured documents.

Ask Ops Copilot tests use controlled RAG and OpenAI fakes to verify source metadata, empty-retrieval handling, malformed retrieval handling, empty-question validation, and the API response shape. AI service tests verify that a RAG retrieval failure becomes the project's controlled `AIServiceError` path and returns the existing controlled POST response.

## Dashboard testing

Dashboard tests use temporary event and audit repositories to verify aggregate metrics, status and priority counts, action success/failure counts, audit-entry counts, category/department aggregation, recent-event ordering, empty storage, response validation, and invalid persisted-event handling.

## Error-handling testing

Covered controlled failure paths include invalid audit/event data, malformed RAG result metadata, empty Ask Ops Copilot questions, empty knowledge retrieval, RAG retrieval failure during operational-event analysis, unsupported actions, and unexpected Action Engine executor errors.

## Frontend verification

Frontend verification was manual, not part of the Python test count. The following frontend checks have been reported as completed; they are manual verification records and are not evidenced by the backend repository's automated test suite.

- `npm run typecheck` passed.
- `npm run build` passed.
- New Incident was manually tested.
- Event History was manually tested.
- Audit Logs was manually tested.
- Knowledge was manually tested.
- Ask Ops Copilot was manually tested.
- Dashboard was manually tested.

## Manual end-to-end scenarios actually tested

Manual verification of representative lab, medicine-delivery, and cashless appointment scenarios has been reported, but is not independently evidenced by repository test artifacts.

These manual checks demonstrate representative flows only. They do not establish exhaustive AI coverage or repeatability across every possible healthcare operations scenario.

## Known testing limitations

- No formal LLM benchmark, gold-label evaluation dataset, or repeated-run consistency benchmark exists yet.
- The Python suite uses test doubles for OpenAI and selected service paths; it does not call live OpenAI services or external enterprise systems.
- Simulated action executors do not prove real CRM, hospital, ticketing, notification, or email-delivery integrations.
- JSON persistence is tested as an MVP local store, not as a concurrent production database.
- Manual frontend verification is reported separately from automated backend tests.
- Architectural reviews identified risks and guided hardening, but are not counted as test execution.
