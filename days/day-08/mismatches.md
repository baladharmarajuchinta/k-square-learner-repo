# Where the IT guide and the systems do not match

The IT guide has three mistakes. We found the first one together in class. I identified the other two through read-only integration testing.

## Mismatch 1: the finance amount (found in class)

- **The guide says:** The amount column in the Finance CSV file contains premium payments in rupees.
- **What I saw (and the command):** I ran `grep MM-POL-23310 finance-drop/premiums_paid_2026-12-22.csv` and found the amount 1845000. Running `python3 pull_claim.py C-1204` originally displayed Rs 18,45,000. The amount is stored in paise, not rupees. After dividing it by 100, the program displayed the expected premium of Rs 18,450.
- **What would go wrong if we trusted the guide:** Premium amounts would be overstated by 100 times. Claims handlers could make incorrect payment verification decisions, and financial reports could contain misleading figures.

## Mismatch 2

- **System:** CustomerHub and PolicyMaster.
- **The guide says:** CustomerHub copies policy start dates from PolicyMaster, and both systems always show the same date.
- **What I saw (and the command):** I ran `python3 pull_claim.py C-1208`. CustomerHub showed the policy start date as 1 October 2021, while PolicyMaster showed 1 October 2026. The dates differ by five years. The incident occurred on 20 November 2026, and the policy has a 24-month waiting period for joint replacement.
- **What would go wrong if we trusted the guide:** Using CustomerHub's date would incorrectly suggest that the waiting period had been completed. According to PolicyMaster, the waiting period ends on 1 October 2028. This could lead to an incorrect eligibility decision on a claim worth Rs 3,40,000. PolicyMaster should be trusted for policy dates and coverage, and the discrepancy should be flagged for review.

## Mismatch 3

- **System:** PolicyMaster.
- **The guide says:** PolicyMaster supports 60 API calls per minute, shared across all users.
- **What I saw (and the command):** I ran `python3 check_limit.py` twice, waiting 60 seconds before each test. Both tests attempted 15 requests. The first 10 succeeded, and the remaining five returned HTTP 429 with the message "TOO MANY CALLS. TRY LATER." The observed limit was 10 calls per minute rather than the documented 60.
- **What would go wrong if we trusted the guide:** Building an integration based on 60 calls per minute could cause frequent request failures, delay claim assessments and disrupt PolicyMaster access for branch offices. The actual shared limit should be confirmed with IT before building the production integration.