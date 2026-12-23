
# Day 08 - Meridian Systems Integration
# Pulls claim information from four systems.
# Read-only integration with preliminary policy validation.

import csv
import json
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

CLAIMDESK = "http://localhost:8001"
CUSTOMERHUB = "http://localhost:8002"
POLICYMASTER = "http://localhost:8003"
FINANCE_FOLDER = Path(__file__).parent / "finance-drop"


def ask(url):
    """Calls a system and returns its response and execution time."""
    start = time.time()

    try:
        with urllib.request.urlopen(url, timeout=10) as reply:
            text = reply.read().decode()

    except urllib.error.HTTPError as error:
        print(f"  The system said no ({error.code}) to {url}")
        sys.exit(1)

    except urllib.error.URLError:
        print(f"  No answer from {url}. Are the systems running? Run: bash start-systems.sh")
        sys.exit(1)

    return text, time.time() - start


def rupees(amount):
    """Formats an amount using the Indian numbering system."""
    digits = str(int(amount))
    groups = [digits[-3:]]
    rest = digits[:-3]

    while rest:
        groups.insert(0, rest[-2:])
        rest = rest[:-2]

    return "Rs " + ",".join(groups)


def main():

    if len(sys.argv) != 2:
        print("Give one claim id, for example: python3 pull_claim.py C-1204")
        sys.exit(1)

    claim_id = sys.argv[1]

    # 1. ClaimDesk - Claims system

    text, secs = ask(f"{CLAIMDESK}/claims/{claim_id}")
    claim = json.loads(text)

    print(f"\n=== Claim {claim_id} ===")
    print(f"ClaimDesk ({secs:.1f} s)")
    print(f"  Type and amount:   {claim['claim_type']}, {rupees(claim['amount_claimed_inr'])} claimed")
    print(f"  Incident date:     {claim['incident_date']}")
    print(f"  Received:          {claim['received_on']}")
    print(f"  Status:            {claim['status']}")

    # 2. CustomerHub - Customer records

    text, secs = ask(f"{CUSTOMERHUB}/customers/{claim['customer_id']}")
    customer = json.loads(text)

    policy_copy = next(
        p for p in customer["policies"]
        if p["policy_no"] == claim["policy_no"]
    )

    print(f"CustomerHub ({secs:.1f} s)")
    print(f"  Customer:          {customer['name']}, {customer['city']}, phone {customer['phone']}")
    print(f"  Policy start:      {policy_copy['policy_start']}")

    # 3. PolicyMaster - Authoritative policy information

    text, secs = ask(f"{POLICYMASTER}/policy?no={claim['policy_no']}")
    policy = ET.fromstring(text)

    waits = [
        f"{w.get('cover')} {w.get('months')} months"
        for w in policy.find("WAITING_PERIODS")
    ]

    print(f"PolicyMaster ({secs:.1f} s)")
    print(f"  Policy:            {policy.findtext('POLICY_NO')}, {policy.findtext('PRODUCT')}, {policy.findtext('STATUS')}")
    print(f"  Policy start:      {policy.findtext('START_DATE')}")
    print(f"  Sum insured:       {rupees(policy.findtext('SUM_INSURED'))}")
    print(f"  Members covered:   {', '.join(m.text for m in policy.find('MEMBERS')) or 'not listed'}")
    print(f"  Waiting periods:   {', '.join(waits) or 'none'}")

    # 4. Finance - Nightly premium payment file

    newest = sorted(
        FINANCE_FOLDER.glob("premiums_paid_*.csv")
    )[-1]

    with open(newest, newline="") as f:
        rows = [
            r for r in csv.DictReader(f)
            if r["policy_no"] == claim["policy_no"]
        ]

    print(f"Finance (file {newest.name})")

    for r in rows:

        # Convert paise into rupees
        premium = int(r["amount"]) // 100

        print(f"  Premium paid:      {rupees(premium)} on {r['paid_on']} (receipt {r['receipt_no']})")

        # Detect suspicious premium values
        if premium > int(policy.findtext("SUM_INSURED")):
            print("  CHECK THIS:        the premium is bigger than the sum insured. Wrong unit?")

    if not rows:
        print("  Premium paid:      no row for this policy in the file")

    # 5. Policy check: can Sunita go ahead with this claim?

    problems = []

    # Check 1: Claim must be ready for assessment
    if claim["status"] != "Ready for assessment":
        problems.append(
            "the claim is not ready: " + claim["status"]
        )

    # Check 2: Policy must be active
    if policy.findtext("STATUS") != "ACTIVE":
        problems.append("the policy is not active")

    # Check 3: This year's premium must be paid
    if not rows:
        problems.append("this year's premium is not paid")

    # Final preliminary policy decision
    if problems:
        print("Policy check:        STOP, " + "; ".join(problems))
    else:
        print("Policy check:        OK, the claim can go to assessment")

    print()


if __name__ == "__main__":
    main()
