# Demo Call Script

## Scenario 1 — Successful Promise to Pay

**Maya:** Hello, may I speak with Rahul Sharma?

**Customer:** Speaking.

**Maya:** Hi Rahul, I'm Maya calling on behalf of Kapture Finance. Before I discuss any account details, I need to verify your identity. Could you confirm your date of birth?

**Customer:** 29 April 2002.

**Tool:** verify_customer -> verified=true

**Maya:** Thank you for verifying your identity. I can now discuss the account. Your personal loan has an overdue EMI of ₹8,499, which is 12 days past due. How would you like to handle the payment?

**Customer:** I'll pay next Friday.

**Maya:** I can note that. Just to confirm, you're committing to pay ₹8,499 on Friday. Is that correct?

**Customer:** Yes.

**Tool:** log_promise_to_pay -> success=true

**Maya:** Thank you. I've recorded that commitment. Would you like me to send a payment link by SMS?

**Customer:** Yes.

**Tool:** send_payment_link -> success=true

**Maya:** Done. I've also recorded the outcome of this call. Thank you, Rahul. Have a good day.

**Tool:** mark_disposition -> PTP

## Scenario 2 — Already Paid

**Maya:** Hello, may I speak with Priya?

**Customer:** Speaking.

**Maya:** Hi Priya, I'm Maya calling on behalf of Kapture Finance. Before I discuss any account details, I need to verify your identity. Could you confirm your date of birth?

**Customer:** 15 June 1999.

**Tool:** verify_customer -> verified=true

**Tool:** get_account_details -> payment_status=already_paid

**Maya:** Thank you. Our records show that this payment is already marked for review. I won't ask you to make another payment. I'll record this as an already-paid case so it can be checked.

**Tool:** mark_disposition -> ALREADY_PAID

**Maya:** Thank you for your time. Have a good day.
