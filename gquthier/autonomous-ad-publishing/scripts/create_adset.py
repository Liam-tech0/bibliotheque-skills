#!/usr/bin/env python3
"""
Meta Ads — Phase E: Create Ad Set (PAUSED)
Supports LEADS (ON_AD form) and CONVERSION (WEBSITE pixel) modes.

Usage:
  # LEADS
  python3 create_adset.py \
    --campaign-id 120xxxxxxx \
    --name "Broad — 25-55" \
    --mode LEADS \
    --form-id 120yyyyyyy \
    --daily-budget 2000 \
    --countries US \
    --age-min 25 --age-max 55 \
    --dsa-beneficiary "Your Company" --dsa-payor "Your Company"

  # CONVERSION
  python3 create_adset.py \
    --campaign-id 120xxxxxxx \
    --name "Broad — Conversion" \
    --mode CONVERSION \
    --pixel-id 1234567890 \
    --pixel-event Lead \
    --landing-url https://yoursite.com/landing \
    --daily-budget 5000 \
    --countries US GB CA \
    --dsa-beneficiary "Your Company" --dsa-payor "Your Company"
"""

import os
import sys
import json
import argparse
import urllib.request
import urllib.parse

TOKEN = os.environ.get("META_ACCESS_TOKEN", "")
ACT = os.environ.get("META_AD_ACCOUNT", "")
PAGE_ID = os.environ.get("META_PAGE_ID", "")
GV = os.environ.get("META_GRAPH_VERSION", "v21.0")
BASE = f"https://graph.facebook.com/{GV}"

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
    parser = argparse.ArgumentParser(description="Create a Meta Ads ad set (PAUSED)")
    parser.add_argument("--campaign-id", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--mode", required=True, choices=["LEADS", "CONVERSION"])
    parser.add_argument("--daily-budget", type=int, default=1500,
                        help="In cents (1500 = $15 or €15)")
    parser.add_argument("--countries", nargs="+", default=["US"])
    parser.add_argument("--age-min", type=int, default=18)
    parser.add_argument("--age-max", type=int, default=65)
    # LEADS
    parser.add_argument("--form-id", help="Lead form ID (LEADS mode)")
    # CONVERSION
    parser.add_argument("--pixel-id", help="Pixel ID (CONVERSION mode)")
    parser.add_argument("--pixel-event", default="LEAD",
                        help="Custom event type: LEAD, PURCHASE, COMPLETE_REGISTRATION, ...")
    parser.add_argument("--landing-url", help="Landing page URL (CONVERSION mode)")
    # DSA (required for EU)
    parser.add_argument("--dsa-beneficiary", default="")
    parser.add_argument("--dsa-payor", default="")
    args = parser.parse_args()

    if not TOKEN or not ACT:
        print("ERROR: set META_ACCESS_TOKEN and META_AD_ACCOUNT env vars")
        sys.exit(1)

    targeting = {
        "geo_locations": {"countries": args.countries},
        "age_min": args.age_min,
        "age_max": args.age_max,
    }

    if args.mode == "LEADS":
        if not args.form_id and not PAGE_ID:
            print("ERROR: --form-id required for LEADS mode (or set META_PAGE_ID for page-only promoted_object)")
            sys.exit(1)
        optimization_goal = "LEAD_GENERATION"
        destination_type = "ON_AD"
        promoted_object = json.dumps({"page_id": PAGE_ID})
    else:  # CONVERSION
        if not args.pixel_id:
            print("ERROR: --pixel-id required for CONVERSION mode")
            sys.exit(1)
        optimization_goal = "OFFSITE_CONVERSIONS"
        destination_type = "WEBSITE"
        promoted_object = json.dumps({
            "pixel_id": args.pixel_id,
            "custom_event_type": args.pixel_event.upper(),
        })

    payload = {
        "name": args.name,
        "campaign_id": args.campaign_id,
        "billing_event": "IMPRESSIONS",
        "optimization_goal": optimization_goal,
        "bid_strategy": "LOWEST_COST_WITHOUT_CAP",  # required when no bid amount (G2)
        "daily_budget": str(args.daily_budget),
        "destination_type": destination_type,
        "promoted_object": promoted_object,
        "targeting": json.dumps(targeting),
        "status": "PAUSED",
    }

    # DSA — required for EU targeting (G3)
    if args.dsa_beneficiary:
        payload["dsa_beneficiary"] = args.dsa_beneficiary
    if args.dsa_payor:
        payload["dsa_payor"] = args.dsa_payor

    print(f"Creating ad set: {args.name} ({args.mode}) ...")
    result, err = post(f"{ACT}/adsets", payload)

    if err:
        print(f"\n❌ API Error:\n{json.dumps(err, indent=2)}")
        sys.exit(1)

    adset_id = result["id"]
    print(f"\n✅ Ad set created (PAUSED)")
    print(f"   adset_id = {adset_id}")
    print(f"\nNext: upload images, create creatives and ads with --adset-id {adset_id}")

if __name__ == "__main__":
    main()
