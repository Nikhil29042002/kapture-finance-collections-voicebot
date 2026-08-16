# Kapture Finance — Collections Voicebot

## What this project contains

This is a submission-ready implementation for the AI Delivery Intern take-home assignment.

- `HLD.docx` — high-level design document
- `architecture.png` — architecture diagram
- `system_prompt.txt` — final Maya system prompt
- `vapi_tools.json` — custom tool schemas
- `vapi_config.json` — Vapi configuration notes and demo data
- `backend/app.py` — FastAPI mock collections backend
- `backend/test_app.py` — security and workflow tests
- `requirements.txt` — Python dependencies
- `demo_script.md` — exact demo call scripts
- `VAPI_SETUP.md` — Vapi dashboard setup

## Design principle

The LLM is responsible for conversation understanding and proposing tool calls.
It is not the security boundary.

The backend maintains authentication state and rejects account access and
payment actions when the customer is not authenticated. This directly addresses
the assignment requirement that authentication be state-enforced rather than
prompt-discretionary.

## Run locally

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
uvicorn backend.app:app --reload --port 8000
```

Health check:

`GET http://127.0.0.1:8000/health`

Run tests:

```bash
pytest -q
```

## Vapi connection

Vapi custom tools call a publicly accessible server URL. For local testing,
expose port 8000 with a tunnelling service, then configure the public URL in
Vapi. The project uses `/vapi/webhook` as the single tool-calling endpoint.

The dashboard should contain five function tools matching `vapi_tools.json`:
`verify_customer`, `get_account_details`, `log_promise_to_pay`,
`send_payment_link`, and `mark_disposition`.

## Demo

Use `RAHUL001` for the successful PTP scenario.

Expected flow:
1. Maya identifies herself and requests identity verification.
2. Customer provides `29-04-2002`.
3. `verify_customer` succeeds.
4. Maya retrieves the account.
5. Customer agrees to pay ₹8,499 on a future date.
6. Maya confirms amount/date.
7. `log_promise_to_pay` succeeds.
8. Customer consents to an SMS payment link.
9. `send_payment_link` succeeds.
10. `mark_disposition(PTP)` records the outcome.

Use `PRIYA001` for the already-paid scenario:
1. Verify with `15-06-1999`.
2. Account status is `already_paid`.
3. Maya does not ask for another payment.
4. Maya records `ALREADY_PAID` and explains that the payment will be checked/reviewed.

## Security tests

The backend deliberately rejects:
- account access before authentication
- PTP creation before authentication
- payment-link sending before authentication

This is important because a prompt-only restriction can be bypassed by a
misbehaving model or an unexpected tool call.

## Compliance

The assistant:
- does not reveal debt information to an unverified person
- handles wrong-person calls without disclosing the debt
- immediately honors DNC requests
- stops payment negotiation for disputes
- does not threaten or shame customers
- does not invent balances, fees, discounts, legal consequences, or tool results
- records a final disposition

Calling hours and other jurisdiction/client-specific rules are intentionally
kept in the policy/calling layer rather than hard-coded into the LLM.

## What broke during development

The first design used the prompt as the only authentication control. That was
not strong enough because the model could theoretically call an account tool
before verification.

The fix was to make authentication an explicit application state and enforce
it in the backend. `get_account_details`, `log_promise_to_pay`, and
`send_payment_link` all reject unauthenticated requests.

A second issue was treating "already paid" as a normal payment negotiation.
That was changed to a terminal collection disposition with no second-payment
request.

## What I would improve next

- Replace the in-memory store with the client's collections/CRM API.
- Use an approved identity-verification provider and policy engine.
- Add jurisdiction-specific calling-window and consent controls.
- Add a real payment provider instead of a demo link.
- Add human transfer routing and agent context.
- Add structured call-event telemetry and dashboards.
- Add automated adversarial conversation tests.
- Add production authentication for Vapi webhooks.
- Add encryption, secret management, retention controls, and PII redaction.
