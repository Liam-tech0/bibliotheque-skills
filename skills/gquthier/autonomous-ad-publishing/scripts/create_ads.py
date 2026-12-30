#!/usr/bin/env python3
"""
Meta Ads — Phase F: Create Ad Creative + Ad (PAUSED)
One ad per image. Supports LEADS (lead form CTA) and CONVERSION (website link CTA).

Usage:
  # LEADS — one ad per image hash from upload_images.py
  python3 create_ads.py \
    --adset-id 120xxxxxxx \
    --mode LEADS \
    --form-id 120yyyyyyy \
    --copy "Your ad copy here." \
    --cta SIGN_UP \
    --hashes "HASH1" "HASH2"

  # CONVERSION
  python3 create_ads.py \
    --adset-id 120xxxxxxx \
    --mode CONVERSION \
    --landing-url https://yoursite.com/page \
    --copy "Your ad copy here." \
    --cta LEARN_MORE \
    --hashes "HASH1" "HASH2"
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

CTA_TYPES = [
    "SIGN_UP", "LEARN_MORE", "CONTACT_US", "GET_QUOTE",
    "APPLY_NOW", "BOOK_TRAVEL", "DOWNLOAD", "WATCH_MORE",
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

def create_creative(name, image_hash, copy, cta_type, cta_value):
    link_data = {
        "image_hash": image_hash,
        "message": copy,
        "call_to_action": {
            "type": cta_type,
            "value": cta_value,
        },
    }
    spec = {"page_id": PAGE_ID, "link_data": link_data}

    payload = {
        "name": name,
        "object_story_spec": json.dumps(spec),
    }
    return post(f"{ACT}/adcreatives", payload)

def create_ad(name, adset_id, creative_id):
    payload = {
        "name": name,
        "adset_id": adset_id,
        "creative": json.dumps({"creative_id": creative_id}),
        "status": "PAUSED",
    }
    return post(f"{ACT}/ads", payload)

def main():
    parser = argparse.ArgumentParser(description="Create Meta ads (PAUSED) — one per image hash")
    parser.add_argument("--adset-id", required=True)
    parser.add_argument("--mode", required=True, choices=["LEADS", "CONVERSION"])
    parser.add_argument("--copy", required=True, help="Ad body text")
    parser.add_argument("--cta", default="SIGN_UP", choices=CTA_TYPES)
    parser.add_argument("--hashes", nargs="+", required=True, help="Image hashes from upload step")
    # LEADS
    parser.add_argument("--form-id", help="Lead form ID (LEADS mode)")
    # CONVERSION
    parser.add_argument("--landing-url", help="Landing page URL (CONVERSION mode)")
    args = parser.parse_args()

    if not TOKEN or not ACT or not PAGE_ID:
        print("ERROR: set META_ACCESS_TOKEN, META_AD_ACCOUNT, META_PAGE_ID env vars")
        sys.exit(1)

    if args.mode == "LEADS" and not args.form_id:
        print("ERROR: --form-id required in LEADS mode")
        sys.exit(1)
    if args.mode == "CONVERSION" and not args.landing_url:
        print("ERROR: --landing-url required in CONVERSION mode")
        sys.exit(1)

    if args.mode == "LEADS":
        cta_value = {"lead_gen_form_id": args.form_id}
    else:
        cta_value = {"link": args.landing_url}

    created = []
    for i, h in enumerate(args.hashes, 1):
        base_name = f"Ad {i:02d}"
        print(f"  [{i}/{len(args.hashes)}] Creating creative for hash {h[:12]}... ...", end=" ")

        creative, err = create_creative(f"Creative {i:02d}", h, args.copy, args.cta, cta_value)
        if err:
            print(f"❌ creative error\n     {json.dumps(err)}")
            continue
        creative_id = creative["id"]
        print(f"creative={creative_id}", end=" ")

        ad, err = create_ad(base_name, args.adset_id, creative_id)
        if err:
            print(f"❌ ad error\n     {json.dumps(err)}")
            continue
        ad_id = ad["id"]
        print(f"ad={ad_id} ✅")
        created.append({"creative_id": creative_id, "ad_id": ad_id, "image_hash": h})

    print(f"\n── Created {len(created)}/{len(args.hashes)} ads (all PAUSED) ──")
    print(json.dumps(created, indent=2))

    out_path = "created_ads.json"
    with open(out_path, "w") as f:
        json.dump(created, f, indent=2)
    print(f"\nSaved to {out_path}")
    print("\nActivate in Meta Ads Manager when ready — never activate programmatically without review.")

if __name__ == "__main__":
    main()
