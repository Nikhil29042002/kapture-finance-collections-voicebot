from fastapi.testclient import TestClient
from app import app, CUSTOMERS, DISPOSITIONS, PTPS

client = TestClient(app)


def setup_function():
    CUSTOMERS["RAHUL001"]["authenticated"] = False
    CUSTOMERS["PRIYA001"]["authenticated"] = False
    PTPS.clear()
    DISPOSITIONS.clear()


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_account_is_blocked_before_authentication():
    response = client.post("/get_account_details", json={"customer_id": "RAHUL001"})
    assert response.status_code == 403


def test_verification_success_then_account_access():
    verify = client.post("/verify_customer", json={
        "customer_id": "RAHUL001",
        "verification_value": "29-04-2002"
    })
    assert verify.json()["verified"] is True

    account = client.post("/get_account_details", json={"customer_id": "RAHUL001"})
    body = account.json()
    assert body["overdue_amount"] == 8499
    assert body["days_past_due"] == 12


def test_wrong_verification_does_not_authenticate():
    verify = client.post("/verify_customer", json={
        "customer_id": "RAHUL001",
        "verification_value": "01-01-2000"
    })
    assert verify.json()["verified"] is False

    account = client.post("/get_account_details", json={"customer_id": "RAHUL001"})
    assert account.status_code == 403


def test_ptp_requires_authentication():
    response = client.post("/log_promise_to_pay", json={
        "customer_id": "RAHUL001",
        "amount": 8499,
        "promise_date": "2099-08-21"
    })
    assert response.status_code == 403


def test_ptp_after_authentication():
    client.post("/verify_customer", json={
        "customer_id": "RAHUL001",
        "verification_value": "29-04-2002"
    })
    response = client.post("/log_promise_to_pay", json={
        "customer_id": "RAHUL001",
        "amount": 8499,
        "promise_date": "2099-08-21"
    })
    assert response.status_code == 200
    assert response.json()["success"] is True


def test_dnc_disposition():
    response = client.post("/mark_disposition", json={
        "customer_id": "RAHUL001",
        "disposition": "DNC",
        "notes": "Customer requested no further calls."
    })
    assert response.status_code == 200
    assert response.json()["success"] is True


def test_already_paid_customer():
    client.post("/verify_customer", json={
        "customer_id": "PRIYA001",
        "verification_value": "15-06-1999"
    })
    account = client.post("/get_account_details", json={"customer_id": "PRIYA001"})
    assert account.json()["payment_status"] == "already_paid"
