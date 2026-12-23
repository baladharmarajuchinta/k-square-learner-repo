Hi Farhan,

Thank you for sharing the IT guide and providing access for our claims integration testing.
The guide says Finance amounts are in rupees, but 1845000 for MM-POL-23310 appears to represent Rs 18,450.
You can verify this using `grep MM-POL-23310 finance-drop/premiums_paid_2026-12-22.csv`.
Could you confirm whether Finance stores amounts in paise?
The guide says policy dates match, but CustomerHub shows 01/10/2021 and PolicyMaster shows 01/10/2026.
Could you confirm PolicyMaster as the trusted source? Run `python3 pull_claim.py C-1208` to verify.
The guide states 60 calls per minute, but two tests returned HTTP 429 from the 11th call.
Could you confirm the current shared limit using `python3 check_limit.py` in the test environment after a 60-second wait?
We only need read-only access to a test copy until 24 December 2026.
Thank you for helping us make the integration safe and reliable.
Regards, Chinta Bala Dharmaraju
