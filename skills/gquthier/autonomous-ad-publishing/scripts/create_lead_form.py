#!/usr/bin/env python3
"""
Meta Ads — Phase C (LEADS): Create a Lead Form on a Facebook Page
Requires a Page Access Token (not the System User token).

Usage:
  python3 create_lead_form.py \
    --name "Contact Form" \
    --privacy-url https://yoursite.com/privacy \
    --questions FULL_NAME EMAIL PHONE_NUMBER \
    --thank-you-title "Thank you!" \
    --thank-you-body "We'll be in touch shortly."
"""

import os
import sys
import json
import argparse
import urllib.request
import urllib.parse

TOKEN = os.environ.get("META_ACCESS_TOKEN", "")
PAGE_ID = os.environ.get("META_PAGE_ID", "")
GV = os.environ.get("META_GRAPH_VERSION", "v21.0")
BASE = f"https://graph.facebook.com/{GV}"

QUESTION_TYPES = [
    "FULL_NAME", "FIRST_NAME", "LAST_NAME",
    "EMAIL", "PHONE_NUMBER", "CITY", "STATE",
    "COUNTRY", "ZIP", "COMPANY_NAME", "JOB_TITLE",
]

def get_page_token():
    url = f"{BASE}/{PAGE_ID}?fields=access_token&access_token={TOKEN}"
    with urllib.request.urlopen(url) as r:
        data = json.loads(r.read())
    return data.get("access_token", "")

def post(path, data, token):
    data["access_token"] = token
    url = f"{BASE}/{path}"
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(url, data=body, method="POST")
    try:
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read()), None
    except urllib.error.HTTPError as e:
        return None, json.loads(e.read())

def main():
    parser = argparse.ArgumentParser(description="Create a Meta Lead Ads form on a Facebook Page")
    parser.add_argument("--name", required=True, help="Form name (internal)")
    parser.add_argument("--privacy-url", required=True, help="Privacy policy URL (required by Meta API)")
    parser.add_argument("--questions", nargs="+", default=["FULL_NAME", "EMAIL"],
                        choices=QUESTION_TYPES,
                        help="Question types to include in the form")
    parser.add_argument("--thank-you-title", default="Thank you!")
    parser.add_argument("--thank-you-body", default="We will be in touch shortly.")
    args = parser.parse_args()

    if not TOKEN or not PAGE_ID:
        print("ERROR: set META_ACCESS_TOKEN and META_PAGE_ID env vars")
        sys.exit(1)

    print("Fetching Page token ...", end=" ")
    page_token = get_page_token()
    if not page_token:
        print("❌\nERROR: could not get Page token — check System User has Page access")
        sys.exit(1)
    print("✅")

    questions = [{"type": q} for q in args.questions]

    payload = {
        "name": args.name,
        "questions": json.dumps(questions),
        "privacy_policy": json.dumps({"url": args.privacy_url}),
        "thank_you_page": json.dumps({
            "title": args.thank_you_title,
            "body": args.thank_you_body,
        }),
    }

    print(f"Creating lead form: {args.name} ...", end=" ")
    result, err = post(f"{PAGE_ID}/leadgen_forms", payload, page_token)

    if err:
        print(f"❌\n{json.dumps(err, indent=2)}")
        sys.exit(1)

    form_id = result["id"]
    print(f"✅")
    print(f"\n   form_id = {form_id}")
    print(f"\nNote: the form is ACTIVE but only delivers via a published ad.")
    print(f"Use --form-id {form_id} when creating ad sets and ads.")

if __name__ == "__main__":
    main()
