# Day 8 field report: Meridian's systems

**Author:** Chinta Bala Dharmaraju  
**Date:** 23 December 2026

---

## 1. Summary for the COO

The claims team depends on four separate systems to assess claims.
I connected these systems using a read-only program that displays the required information in one place.
All five preliminary policy-check tests produced the expected results.
However, I found three differences between the IT guide and actual system behaviour.
Before building the full solution, we must confirm which system to trust for each piece of information.

**Evidence:** IT guide, `pull_claim.py` and `check_limit.py` test results.

## 2. The four systems, in one line each

- **ClaimDesk:** Holds claim details, claimed amounts, incident dates and claim status.
- **CustomerHub:** Holds customer contact details and copies of policy information.
- **PolicyMaster:** Holds policy details, coverage, covered members and waiting periods.
- **FinPay:** Provides premium payment records through a nightly CSV file, a simple text file containing rows and columns.

**Evidence:** `cat it-guide.md` and `python3 pull_claim.py C-1204`.

## 3. The three mismatches, and why they matter for claims

### Mismatch 1 — Finance amount

The IT guide says premium amounts are stored in rupees. However, the Finance file contains the amount 1845000 for policy MM-POL-23310.

The original program displayed Rs 18,45,000. After converting the amount from paise to rupees by dividing by 100, it displayed the expected premium of Rs 18,450.

If we trusted the guide, premium amounts would be overstated by 100 times, potentially misleading claims handlers.

**Evidence:**

- `grep MM-POL-23310 finance-drop/premiums_paid_2026-12-22.csv`
- `python3 pull_claim.py C-1204`

### Mismatch 2 — Policy start date

The IT guide says CustomerHub and PolicyMaster always show the same policy start date.

For claim C-1208, CustomerHub showed 1 October 2021, while PolicyMaster showed 1 October 2026.

This five-year difference could cause an incorrect decision about whether a claim worth Rs 3,40,000 is eligible for coverage.

**Evidence:** `python3 pull_claim.py C-1208`.

### Mismatch 3 — PolicyMaster request limit

The IT guide says PolicyMaster can handle 60 requests per minute across all users.

I ran two controlled tests, waiting 60 seconds before each test. In both tests, the first 10 requests succeeded, and the remaining five were refused with HTTP 429, an error meaning too many requests.

Building the integration using the documented limit could delay claim assessments and disrupt access for branch offices.

**Evidence:** `python3 check_limit.py`, executed twice.

## 4. Trusted sources

PolicyMaster is the trusted source for policy start dates because the IT guide identifies it as the authoritative system for policies and coverage. CustomerHub only holds a copy of the policy date.

For claim C-1208:

- Claim amount: Rs 3,40,000.
- Incident date: 20 November 2026.
- CustomerHub policy start: 1 October 2021.
- PolicyMaster policy start: 1 October 2026.
- Joint replacement waiting period: 24 months.

If we trusted CustomerHub, we would incorrectly conclude that the waiting period had been completed.

According to PolicyMaster, the waiting period ends on 1 October 2028. Therefore, the waiting period had not been completed when the incident occurred.

The claim should be flagged for further coverage review rather than approved using the incorrect date.

The current program checks claim readiness, active policy status and the presence of a premium payment record. Its OK result means the claim can proceed to assessment, not that it is approved.

**Evidence:** IT guide and `python3 pull_claim.py C-1208`.

## 5. What we still need from IT

- Confirmation from Finance that premium amounts are stored in paise.
- Investigation of the policy start date difference between CustomerHub and PolicyMaster.
- Confirmation of the actual shared request limit for PolicyMaster.
- An updated IT guide reflecting the confirmed findings.
- Temporary read-only access to a test copy until 24 December 2026.

We have not modified any source system. Our integration should remain read-only, and final claim decisions should remain with authorized claims handlers.
