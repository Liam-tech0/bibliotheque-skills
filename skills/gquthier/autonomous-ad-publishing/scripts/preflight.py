#!/usr/bin/env python3
"""
Meta Ads Preflight — Phase B
Checks account status, payment method, page access, Lead Ads ToS / Pixel
before any write operation.
"""

import os
import sys
import json
import urllib.request
import urllib.parse

TOKEN = os.environ.get("META_ACCESS_TOKEN", "")
ACT = os.environ.get("META_AD_ACCOUNT", "")       # e.g. act_1234567890
PAGE_ID = os.environ.get("META_PAGE_ID", "")
GV = os.environ.get("META_GRAPH_VERSION", "v21.0")
BASE = f"https://graph.facebook.com/{GV}"

MODE = sys.argv[1] if len(sys.argv) > 1 else "LEADS"   # LEADS or CONVERSION

def get(path, params=None):
    params = params or {}
    params["access_token"] = TOKEN
    url = f"{BASE}/{path}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url) as r:
        return json.loads(r.read())

def check(label, ok, detail=""):
    status = "✅" if ok else "❌"
    print(f"  {status}  {label}" + (f"  →  {detail}" if detail else ""))
    return ok

def main():
    if not TOKEN or not ACT or not PAGE_ID:
        print("ERROR: set META_ACCESS_TOKEN, META_AD_ACCOUNT, META_PAGE_ID env vars")
        sys.exit(1)

    print(f"\n── Meta Ads Preflight ({MODE} mode) ──────────────────────────\n")
    passed = True

    # Account
    print("[1] Ad Account")
    acct = get(ACT, {"fields": "name,account_status,disable_reason,currency,funding_source"})
    ok = check("Account name", "name" in acct, acct.get("name", "?"))
    passed &= ok
    ok = check("Account active (status=1)", acct.get("account_status") == 1,
               f"status={acct.get('account_status')}  disable_reason={acct.get('disable_reason','none')}")
    passed &= ok
    ok = check("Payment method present", bool(acct.get("funding_source")),
               "add credit card in Business Manager if missing")
    passed &= ok

    # Page
    print("\n[2] Facebook Page")
    page = get(PAGE_ID, {"fields": "name"})
    ok = check("Page accessible", "name" in page, page.get("name", "?"))
    passed &= ok

    # Mode-specific
    if MODE.upper() == "LEADS":
        print("\n[3] Lead Ads ToS")
        tos = get(PAGE_ID, {"fields": "leadgen_tos_accepted"})
        ok = check("Lead Ads ToS accepted", tos.get("leadgen_tos_accepted", False),
                   "if false → visit facebook.com/ads/leadgen/tos?page_id=" + PAGE_ID)
        passed &= ok

    elif MODE.upper() == "CONVERSION":
        print("\n[3] Pixels")
        pixels = get(f"{ACT}/adspixels", {"fields": "id,name"})
        data = pixels.get("data", [])
        ok = check("At least one pixel on account", len(data) > 0)
        passed &= ok
        for px in data:
            print(f"       pixel: {px['id']}  {px['name']}")

    print(f"\n── Result: {'GO ✅ — all checks passed' if passed else 'NO-GO ❌ — fix issues above before writing'} ──\n")
    sys.exit(0 if passed else 1)

if __name__ == "__main__":
    main()
