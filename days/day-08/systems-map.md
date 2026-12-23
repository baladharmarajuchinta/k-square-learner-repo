# Meridian's systems map

**The connection ladder (best first):**

1. **Official API:** the system answers programs on purpose. It is the owner's promise.
2. **Database copy:** read-only, from a copy of the database, never the live one.
3. **File drop:** the system puts a file in a folder on a schedule.
4. **Screen automation:** a robot clicks the screens like a person. Only if nothing else exists.

**Exit plan:** if this connection stops working, or the system changes, what do we do?

---

## ClaimDesk

- **What it holds:** Claim ID, customer ID, policy number, claim type, claimed amount, incident date, received date and claim status.
- **Trusted source for:** Claim details and claim status.
- **Owner (who says yes to access):** Claims Operations.
- **How we connect (ladder step and how):** Step 1 — Official API. We send a GET request to `/claims/{claim_id}` and receive data in JSON format.
- **How fresh is the data:** The current recorded claim status when requested. Handlers update the status manually.
- **Does the IT guide match what you saw?** Yes, for the tested claims. The API returned the expected claim information, including the incomplete document status for C-1202.
- **Exit plan:** Contact Claims Operations and IT to restore API access. If necessary, request an approved read-only database copy or file export.

## CustomerHub

- **What it holds:** Customer ID, name, city, phone number and associated policies.
- **Trusted source for:** Customer contact details.
- **Owner (who says yes to access):** Sales and Service.
- **How we connect (ladder step and how):** Step 1 — Official API. We send a GET request to `/customers/{customer_id}` and receive data in JSON format.
- **How fresh is the data:** It returns the currently stored customer information. Copied policy dates may be outdated. The synchronization frequency has not been confirmed.
- **Does the IT guide match what you saw?** Partially. Customer details were available, but for C-1208, CustomerHub showed 1