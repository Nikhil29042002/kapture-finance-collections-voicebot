from datetime import date, datetime, timezone
from typing import Any
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel

app = FastAPI(title="Kapture Finance Collections Mock API", version="1.0.0")

# Demo-only in-memory data. Never use real customer data.
CUSTOMERS = {
    "RAHUL001": {
        "name": "Rahul Sharma",
        "dob": "29-04-2002",
        "loan_type": "Personal Loan",
        "overdue_amount": 8499,
        "days_past_due": 12,
        "payment_status": "overdue",
        "authenticated": False,
    },
    "PRIYA001": {
        "name": "Priya",
        "dob": "15-06-1999",
        "loan_type": "Personal Loan",
        "overdue_amount": 6200,
        "days_past_due": 9,
        "payment_status": "already_paid",
        "authenticated": False,
    },
}

DISPOSITIONS = []
PTPS = []
EVENTS = []


def record(event: str, **data: Any):
    EVENTS.append({"timestamp": datetime.now(timezone.utc).isoformat(), "event": event, **data})


class VerifyRequest(BaseModel):
    customer_id: str
    verification_value: str


class AccountRequest(BaseModel):
    customer_id: str


class PTPRequest(BaseModel):
    customer_id: str
    amount: float
    promise_date: date


class PaymentLinkRequest(BaseModel):
    customer_id: str
    channel: str


class DispositionRequest(BaseModel):
    customer_id: str
    disposition: str
    notes: str


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/verify_customer")
def verify_customer(req: VerifyRequest):
    customer = CUSTOMERS.get(req.customer_id)
    if not customer:
        return {"verified": False, "reason": "not_found"}

    verified = req.verification_value.strip() == customer["dob"]
    customer["authenticated"] = verified
    record("verification", customer_id=req.customer_id, verified=verified)
    return {"verified": verified, "customer_id": req.customer_id if verified else None}


@app.post("/get_account_details")
def get_account_details(req: AccountRequest):
    customer = CUSTOMERS.get(req.customer_id)
    if not customer or not customer["authenticated"]:
        raise HTTPException(status_code=403, detail="Customer is not authenticated")

    record("account_access", customer_id=req.customer_id)
    return {
        "customer_id": req.customer_id,
        "loan_type": customer["loan_type"],
        "overdue_amount": customer["overdue_amount"],
        "days_past_due": customer["days_past_due"],
        "currency": "INR",
        "payment_status": customer["payment_status"],
    }


@app.post("/log_promise_to_pay")
def log_promise_to_pay(req: PTPRequest):
    customer = CUSTOMERS.get(req.customer_id)
    if not customer or not customer["authenticated"]:
        raise HTTPException(status_code=403, detail="Customer is not authenticated")
    if req.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be positive")
    if req.promise_date < date.today():
        raise HTTPException(status_code=400, detail="Promise date cannot be in the past")

    ptp = {
        "ptp_id": f"PTP-{len(PTPS)+1001}",
        "customer_id": req.customer_id,
        "amount": req.amount,
        "promise_date": req.promise_date.isoformat(),
        "status": "recorded",
    }
    PTPS.append(ptp)
    record("ptp_recorded", **ptp)
    return {"success": True, **ptp}


@app.post("/send_payment_link")
def send_payment_link(req: PaymentLinkRequest):
    customer = CUSTOMERS.get(req.customer_id)
    if not customer or not customer["authenticated"]:
        raise HTTPException(status_code=403, detail="Customer is not authenticated")
    if req.channel != "sms":
        raise HTTPException(status_code=400, detail="Only SMS is supported in the demo")

    record("payment_link_sent", customer_id=req.customer_id, channel=req.channel)
    return {
        "success": True,
        "payment_link_sent": True,
        "channel": req.channel,
        "demo_link": "https://pay.example.test/kapture/RAHUL001"
    }


@app.post("/mark_disposition")
def mark_disposition(req: DispositionRequest):
    allowed = {
        "PTP", "CANNOT_PAY", "DISPUTE", "ALREADY_PAID", "WRONG_PERSON",
        "DNC", "CALLBACK", "ESCALATED", "NO_ANSWER", "VOICEMAIL"
    }
    if req.disposition not in allowed:
        raise HTTPException(status_code=400, detail="Invalid disposition")

    item = {
        "customer_id": req.customer_id,
        "disposition": req.disposition,
        "notes": req.notes,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    DISPOSITIONS.append(item)
    record("disposition", **item)
    return {"success": True, **item}


# Optional generic Vapi webhook adapter.
# It accepts a Vapi-style tool-calls message and routes each function call.
@app.post("/vapi/webhook")
async def vapi_webhook(request: Request):
    payload = await request.json()
    message = payload.get("message", {})
    if message.get("type") != "tool-calls":
        return {"ok": True}

    results = []
    for call in message.get("toolCallList", []):
        name = call.get("function", {}).get("name")
        args = call.get("function", {}).get("arguments", {})
        try:
            if name == "verify_customer":
                result = verify_customer(VerifyRequest(**args))
            elif name == "get_account_details":
                result = get_account_details(AccountRequest(**args))
            elif name == "log_promise_to_pay":
                result = log_promise_to_pay(PTPRequest(**args))
            elif name == "send_payment_link":
                result = send_payment_link(PaymentLinkRequest(**args))
            elif name == "mark_disposition":
                result = mark_disposition(DispositionRequest(**args))
            else:
                result = {"success": False, "error": f"Unknown tool: {name}"}
        except HTTPException as exc:
            result = {"success": False, "error": exc.detail}
        except Exception as exc:
            result = {"success": False, "error": str(exc)}

        results.append({
            "toolCallId": call.get("id"),
            "result": result
        })

    return {"results": results}
