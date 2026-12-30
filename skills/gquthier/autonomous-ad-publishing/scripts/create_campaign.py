#!/usr/bin/env python3
"""
Meta Ads — Phase D: Create Campaign (PAUSED)
Usage: python3 create_campaign.py --name "My Campaign" --objective OUTCOME_LEADS
"""

import os
import sys
import json
import argparse
import urllib.request
import urllib.parse

TOKEN = os.environ.get("META_ACCESS_TOKEN", "")
ACT = os.environ.get("META_AD_ACCOUNT", "")
GV = os.environ.get("META_GRAPH_VERSION", "v21.0")
BASE = f"https://graph.facebook.com/{GV}"

OBJECTIVES = [
    "OUTCOME_LEADS",
    "OUTCOME_SALES",
    "OUTCOME_TRAFFIC",
    "OUTCOME_AWARENESS",
    "OUTCOME_ENGAGEMENT",
    "OUTCOME_APP_PROMOTION",
]

def post(path, data):
    data["access_token"] = TOKEN
    url = f"{BASE}/{path}"
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=body, method="POST")
    try:
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read()), None
    except urllib.error.HTTPError as e:
        return None, json.loads(e.read())

def main():
    parser = argparse.ArgumentParser(description="Create a Meta Ads campaign (PAUSED)")
    parser.add_argument("--name", required=True, help="Campaign name")
    parser.add_argument("--objective", default="OUTCOME_LEADS",
                        choices=OBJECTIVES, help="Campaign objective")
    parser.add_argument("--special-categories", default="",
                        help='Comma-separated: HOUSING,EMPLOYMENT,CREDIT,ISSUES_ELECTIONS_POLITICS (or empty)')
    args = parser.parse_args()

    if not TOKEN or not ACT:
        print("ERROR: set META_ACCESS_TOKEN and META_AD_ACCOUNT env vars")
        sys.exit(1)

    cats = [c.strip() for c in args.special_categories.split(",") if c.strip()]

    payload = {
        "name": args.name,
        "objective": args.objective,
        "status": "PAUSED",
        "is_adset_budget_sharing_enabled": "false",  # required when budget is at ad set level (G1)
        "special_ad_categories": json.dumps(cats),
    }

    print(f"Creating campaign: {args.name} ({args.objective}) ...")
    result, err = post(f"{ACT}/campaigns", payload)

    if err:
        print(f"\n❌ API Error:\n{json.dumps(err, indent=2)}")
        sys.exit(1)

    campaign_id = result["id"]
    print(f"\n✅ Campaign created (PAUSED)")
    print(f"   campaign_id = {campaign_id}")
    print(f"\nNext: create ad sets with --campaign_id {campaign_id}")

if __name__ == "__main__":
    main()
