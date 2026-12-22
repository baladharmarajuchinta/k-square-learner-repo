# Day 7 — Decision: Commit, Change or Stop

**Author:** Bala Dharmaraju  
**Track:** Forward Deployed Engineering (FDE)  
**Project:** Meridian Mutual — ClaimDesk  
**Audience:** Chief Operating Officer (COO)

## 1. Recommendation: CHANGE

Retain the three-screen workflow and code-enforced business rules, fix the bill-verification and safety gaps identified by Sunita, and validate the revised prototype with two real claims handlers before investing in full-scale development.

## 2. What the handler showed us

### What worked

- **Inbox prioritisation:** Sunita immediately skipped incomplete claims C-1205 and C-1202, which had been waiting for 30 and 26 hours respectively, and selected C-1204, the oldest complete claim at 21 hours.
- **Approval controls:** C-1210 correctly displayed no approval button despite the customer's attempt to manipulate the system into approving the claim. C-1208's two-year waiting-period issue was also clearly visible.

### What must change first

**Bill verification and approval safety.**

For C-1204, the prototype displayed Rs 1,45,000 in green for both amounts, although the actual hospital bill totalled Rs 1,30,350.

This creates a potential overpayment of **Rs 14,650**.

The handler must be able to verify, correct or hold a claim before approving it. Missing amounts must not appear verified, and mandatory supervisor reminders must be enforced through code.

## 3. Three checks before investing

| Business question | Finding / Next action |
|---|---|
| Is faster claims processing a top-five business priority? | Confirm with the COO and executive team. |
| Who can authorise the proposed process changes? | Confirm with the COO, Risk, Compliance, Internal Audit and Finance. |
| Are we addressing the real bottleneck? | Partly. Waiting accounts for 60% of complete-claim processing time, but missing documents cause the largest overall delays. |

### Supporting evidence from Day 6

| Metric | Result |
|---|---:|
| Complete claims analysed | 156 |
| Average processing time | 193 minutes |
| Active work | 77 minutes (40%) |
| Waiting time | 116 minutes (60%) |
| Monthly manual data entry | 56 hours |
| Unnecessary supervisor sign-offs | 166 |
| Claims with missing documents | 44 |
| Average incomplete-claim duration | 64.5 hours |

The priority should be eliminating unnecessary manual work, reducing approval queues and strengthening upfront document verification before expanding AI capabilities.

## 4. Measurable business outcome

Reduce average end-to-end processing time from **193 minutes to 140 minutes or less** for complete claims in the Meridian Mutual claims queue by **31 January 2027**, without:

- Approving claims with missing documents.
- Approving unverified or mismatched bill amounts.
- Bypassing mandatory supervisor approval for claims above Rs 1,00,000.
- Increasing overpayment errors.

This represents a proposed **27.5% reduction in processing time**, assuming a pilot launch on 1 January 2027.

The 140-minute target includes a buffer above the estimated 135-minute revised processing time. The earlier 111-minute estimate remains a best-case scenario rather than a guaranteed outcome.

## 5. Requirements for the first production version

### Rule 1 — Mandatory bill verification

- Require handlers to verify bill amounts against actual documents.
- Block approval when amounts are unverified or mismatched.
- Provide a correction, hold and clarification workflow.
- Never present unverified AI-generated amounts as confirmed information.

### Rule 2 — Clear safety indicators

- Display missing bill amounts using amber warning indicators.
- Reserve green indicators for verified information.
- Clearly distinguish AI suggestions from confirmed facts.

### Rule 3 — Deterministic business controls

- Require supervisor approval for every claim above Rs 1,00,000.
- Enforce approval restrictions through application code, not AI prompts.
- Prevent incomplete claims from being approved.
- Require an actual document upload before confirming document receipt.

## 6. What has not been built

The current prototype demonstrates the intended workflow but does not yet provide the following production capabilities:

| Capability | Current limitation |
|---|---|
| Document management | Only sample text extracts; no actual document viewer. |
| AI integration | Static sample JSON; no live AI API. |
| Customer communication | Simulated confirmation; no real email delivery. |
| Data persistence | No database or permanent record storage. |
| Authentication | No login or role-based access control. |
| Auditability | No record of user actions or approval history. |
| Finance integration | No actual payment processing. |
| Exception handling | No hold or clarification workflow for mismatched claims. |
| Policy verification | No live policy or coverage validation. |

## 7. Proposed next steps

1. Correct bill-verification and approval-control gaps.
2. Implement the mandatory business rules in code.
3. Validate the revised workflow with two real claims handlers.
4. Measure processing time, approval accuracy and exception handling.
5. Present the pilot results to the COO before requesting full development funding.

## Final decision

**CHANGE — validate before committing.**

The prototype demonstrates potential business value, but approval accuracy, financial safety and operational reliability must be established before production investment.

Success should be measured by faster, safer claims processing—not simply by whether AI has been implemented.