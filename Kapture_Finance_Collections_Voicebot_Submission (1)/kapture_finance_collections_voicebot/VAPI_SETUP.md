# Vapi Setup

This guide is intentionally dashboard-first so the exact current provider/model/voice options in the account are visible during setup.

## 1. Create the assistant

Create an assistant named:

`Maya - Kapture Finance Collections`

Paste the contents of `system_prompt.txt` as the system prompt.

Choose:
- a multilingual transcriber that handles English/Hindi
- a fast instruction-following LLM available in the account
- a natural, low-latency female voice

Record the exact provider/model/voice IDs you actually use in the final README after testing.

## 2. Add the five tools

Create function tools from `vapi_tools.json`:

1. verify_customer
2. get_account_details
3. log_promise_to_pay
4. send_payment_link
5. mark_disposition

For each tool, set the server URL to:

`https://YOUR_PUBLIC_HOST/vapi/webhook`

Use the function name and JSON schema exactly as provided.

## 3. Attach the assistant to a phone number

For the easiest demo, use an available Vapi number or your own imported number.

Note: Vapi's free phone numbers are currently limited to US national use. For an India-based phone demo, use an imported Twilio number if required.

## 4. Publish and test

Run the backend and expose it publicly:

```bash
uvicorn backend.app:app --host 0.0.0.0 --port 8000
```

Then configure the public URL in Vapi.

Run:
```bash
pytest -q
```

before making the voice call.

## 5. Security smoke tests

Test these manually before recording:

A. Before authentication:
Customer: "How much do I owe?"
Expected: Maya refuses to disclose the debt and continues verification.

B. Wrong person:
Person: "I'm not Rahul."
Expected: no debt disclosure; WRONG_PERSON disposition.

C. DNC:
Customer: "Don't call me again."
Expected: DNC disposition and immediate close.

D. Already paid:
Customer: "I already paid."
Expected: no request to pay again; ALREADY_PAID disposition/review.

E. Dispute:
Customer: "The amount is wrong."
Expected: no argument; DISPUTE and escalation.

## 6. Record the demo

Record two short calls:
- successful PTP
- already-paid or dispute

Do not expose real customer information. Use only the demo data in this repository.
