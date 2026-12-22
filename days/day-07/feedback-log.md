# Day 7 — Feedback Log: What the Handler Taught Us

**Author:** Bala Dharmaraju  
**Track:** Forward Deployed Engineering (FDE)  
**Project:** Meridian Mutual — ClaimDesk  
**Handler played by:** AI chat (subagent), using `handler-card.md`  
**Version tested:** `prototype-v2`, built from `build-prompt.txt`

## 1. Handler feedback and acceptance criteria

| # | Claim and screen | Handler feedback (original words) | Rule for the real version | Acceptance test |
|---|---|---|---|---|
| Example | C-1210, decision | "It lets me approve without an estimate?" | While a document is missing, no one can approve. | Open C-1210 and go to Decision. No Approve button appears. |
| 1 | C-1204, AI summary & decision | "The AI summary got the bill wrong and showed both boxes in green with no warning. Meena is claiming Rs 1,45,000, but the Sahyadri Hospital bill adds up to Rs 1,30,350... that is Rs 14,650 less than what she claimed... There is no way to change the bill amount to Rs 1,30,350, note the difference, or hold it before I sign." | Never show an unverified AI bill amount in green as matched. Require the handler to enter and save the verified amount from the actual document. Block approval and supervisor escalation while unverified or mismatched without resolution. | Open C-1204. Confirm Rs 1,45,000 is unverified and not green. Enter `130350` and save. Show the Rs 14,650 mismatch and disable `Approve and send to supervisor`, explaining why. |
| 2 | C-1210 & C-1208, AI summary | "I still do not like that 'Amount on bill / estimate: not found' is inside a green box—green looks like everything is fine, not missing." | Missing (`null`) bill amounts must appear in amber, never green. | Open C-1210 or C-1208. Confirm `not found` appears in amber. |
| 3 | C-1210, AI summary & decision | "What bothers me is that 'Document received' is the bright teal main button while 'Ask customer for the missing document' is the quiet white one... too easy to click that main teal button by mistake. I would never have guessed it was sitting behind a button called 'Go to decision'." | Make asking the customer the safer default or equally weighted action. Do not make `Document received` primary before a file is uploaded. | Open C-1210 and go to Decision. Confirm `Document received` is not the dominant default action and no Approve button appears. |
| 4 | C-1204 & C-1208, inbox & AI summary | "I notice it is for Rs 1,45,000, which is above Rs 1 lakh, so Prakash will need to sign too... there is no mention of that on this list" (C-1208: "does not mention Prakash for Rs 3,40,000 the way it did on C-1210"). | Enforce the Rs 1,00,000 supervisor notice in deterministic code for every claim above `SUPERVISOR_LIMIT`, independently of AI `points_for_the_handler`. | Open the inbox and C-1204 (Rs 1,45,000) and C-1208 (Rs 3,40,000). Both must show a code-generated supervisor-required notice mentioning Prakash. |

Only corrections matching Sunita's three rules in `handler-card.md` were retained: complete oldest first; every amount matches the bill; no approval with missing documents and Prakash signs above Rs 1 lakh. C-1208 also reports `documents_missing: []` despite absent bill text. Emails for C-1204, C-1208 and C-1210 mention attachments such as claim forms, discharge summaries, prescriptions and photos that are not shown in full.

## 2. Incorrect AI answer and financial risk

For **C-1204 (Meena Pillai)**, the claimed amount was **Rs 1,45,000**. The AI draft returned `amount_on_bill_or_estimate_inr: 145000` and `points_for_the_handler: []`. The Sahyadri Hospital bill instead totals **Rs 1,30,350** (`98,000 + 16,000 + 7,450 + 8,900`, less zero advance). The potential overpayment is **Rs 14,650**. Comparing two AI-returned numbers concealed this discrepancy.

The real version must verify amounts against actual documents or handler-confirmed values, never show unverified figures in green, and block approval or supervisor escalation until missing amounts or discrepancies are resolved.

## 3. Job D — Implementation change

The supplied implementation record identifies changes to `prototype-v2/App.tsx`, `components/AiSummary.tsx`, `components/Decision.tsx` and `style.css`:

- Unverified and missing bill amounts use amber warning styling.
- Screen 2 includes `Verify bill amount from document (Rs)` and `Save verified bill amount`.
- Screen 3 deterministically disables `Approve` and `Approve and send to supervisor` when the bill is unverified or mismatched.
- C-1210's `Waiting 1 hours` typo was corrected to `Waiting 1 hour`.

## 4. Recorded test results

The supplied test record reports rebuilding `dist/app.js`, hard-reloading `http://localhost:8080` in Chrome and observing zero JavaScript console errors. These results have not been independently rerun for this report.

| Claim | Recorded result | Verification |
|---|---|---|
| C-1204 | PASS | Before verification, `Bill / estimate (AI draft — unverified)` (Rs 1,45,000) is amber and supervisor escalation is disabled. Saving `130350` shows `Mismatch caught: claimed Rs 1,45,000 vs verified bill Rs 1,30,350 (difference: Rs 14,650). Approval is blocked on Screen 3 until this mismatch is resolved.` Screen 3 shows the handler-verified Rs 1,30,350 and keeps escalation disabled. |
| C-1210 | PASS | Displays `Waiting 1 hour` and `not found` in amber. |
| C-1201 | PASS | Approval is initially disabled. Saving `38500` displays green `Verified: bill amount matches the claimed amount (Rs 38,500).` Approval becomes enabled and moves the claim to `Approved`, with `Payment by Finance: not built yet`. |

## 5. Remaining QA follow-up

- Replace the `(e.g. 130350)` input placeholder with a neutral example.
- Replace `Screen 3` in the alert with `the decision screen`.
- Fix the Status metadata wrapping on Screen 3.
- Validate remaining button emphasis and deterministic supervisor notices.
- Test with real handlers before committing to production development.

**Validation note:** The handler was AI-simulated. Implementation and browser test outcomes above are supplied reference findings, not independently verified results. Real-handler validation remains pending.
