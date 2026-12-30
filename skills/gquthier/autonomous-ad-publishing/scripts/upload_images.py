#!/usr/bin/env python3
"""
Meta Ads — Phase F: Upload images to Ad Account
Returns image hashes needed to create ad creatives.

Usage:
  python3 upload_images.py image1.jpg image2.png image3.jpg
  python3 upload_images.py /path/to/images/*.jpg
"""

import os
import sys
import json
import mimetypes
import urllib.request
import urllib.parse

TOKEN = os.environ.get("META_ACCESS_TOKEN", "")
ACT = os.environ.get("META_AD_ACCOUNT", "")
GV = os.environ.get("META_GRAPH_VERSION", "v21.0")
BASE = f"https://graph.facebook.com/{GV}"

def upload_image(filepath):
    filename = os.path.basename(filepath)
    mime = mimetypes.guess_type(filepath)[0] or "image/jpeg"
    boundary = "----FormBoundary7MA4YWxkTrZu0gW"

    with open(filepath, "rb") as f:
        file_data = f.read()

    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="access_token"\r\n\r\n'
        f"{TOKEN}\r\n"
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="filename"; filename="{filename}"\r\n'
        f"Content-Type: {mime}\r\n\r\n"
    ).encode() + file_data + f"\r\n--{boundary}--\r\n".encode()

    url = f"{BASE}/{ACT}/adimages"
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req) as r:
            result = json.loads(r.read())
            images = result.get("images", {})
            if filename in images:
                return images[filename]["hash"], None
            return None, result
    except urllib.error.HTTPError as e:
        return None, json.loads(e.read())

def main():
    if not TOKEN or not ACT:
        print("ERROR: set META_ACCESS_TOKEN and META_AD_ACCOUNT env vars")
        sys.exit(1)

    files = sys.argv[1:]
    if not files:
        print("Usage: python3 upload_images.py image1.jpg image2.jpg ...")
        sys.exit(1)

    results = {}
    for filepath in files:
        if not os.path.isfile(filepath):
            print(f"  ⚠️  File not found: {filepath}")
            continue
        print(f"  Uploading {os.path.basename(filepath)} ...", end=" ")
        h, err = upload_image(filepath)
        if err:
            print(f"❌\n     {json.dumps(err)}")
        else:
            results[filepath] = h
            print(f"✅  hash={h}")

    if results:
        print("\nImage hashes (use in ad creative object_story_spec):")
        for path, h in results.items():
            print(f"  {os.path.basename(path)}: {h}")

        out_path = "image_hashes.json"
        with open(out_path, "w") as f:
            json.dump({os.path.basename(k): v for k, v in results.items()}, f, indent=2)
        print(f"\nSaved to {out_path}")

if __name__ == "__main__":
    main()
