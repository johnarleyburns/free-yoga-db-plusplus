#!/usr/bin/env python3
"""Search Wikimedia Commons and add review candidates.

Candidates are written to media/candidates.json. Nothing is downloaded,
approved, or embedded in the database. A human must verify the license,
attribution, image quality, and model release before moving an entry into
media/manifest.json.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
CANDIDATES = ROOT / "media/candidates.json"
API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = (
    "fydbpp/0.1 (https://github.com/johnarleyburns/free-yoga-db-plusplus; "
    "media review tool)"
)
LICENSE_URLS = {
    "Public domain": "https://creativecommons.org/publicdomain/mark/1.0/",
    "CC0-1.0": "https://creativecommons.org/publicdomain/zero/1.0/",
    "CC-BY-2.0": "https://creativecommons.org/licenses/by/2.0/",
    "CC-BY-2.5": "https://creativecommons.org/licenses/by/2.5/",
    "CC-BY-3.0": "https://creativecommons.org/licenses/by/3.0/",
    "CC-BY-4.0": "https://creativecommons.org/licenses/by/4.0/",
    "CC-BY-SA-2.0": "https://creativecommons.org/licenses/by-sa/2.0/",
    "CC-BY-SA-2.5": "https://creativecommons.org/licenses/by-sa/2.5/",
    "CC-BY-SA-3.0": "https://creativecommons.org/licenses/by-sa/3.0/",
    "CC-BY-SA-4.0": "https://creativecommons.org/licenses/by-sa/4.0/",
}


def api(params: dict[str, Any]) -> dict[str, Any]:
    url = f"{API}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def strip_html(value: str) -> str:
    text = re.sub(r"<[^>]+>", " ", value or "")
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def canonical_license(short_name: str) -> str | None:
    normalized = (short_name or "").upper().replace("_", "-")
    if any(token in normalized for token in ("NC", "ND", "GFDL", "FAIR")):
        return None
    if "CC0" in normalized:
        return "CC0-1.0"
    if "PUBLIC DOMAIN" in normalized or normalized.startswith("PD"):
        return "Public domain"
    match = re.search(r"CC[ -]BY(-SA)?[ -](\d\.\d)", normalized)
    if not match:
        return None
    suffix = "-SA" if match.group(1) else ""
    return f"CC-BY{suffix}-{match.group(2)}"


def file_page(title: str) -> str:
    return "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"))


def candidate_for(page: dict[str, Any], pose_id: str) -> dict[str, Any] | None:
    imageinfo = (page.get("imageinfo") or [{}])[0]
    metadata = imageinfo.get("extmetadata", {})
    short_name = metadata.get("LicenseShortName", {}).get("value", "")
    license_name = canonical_license(short_name)
    if not license_name:
        return None
    if imageinfo.get("mime", "").startswith("image/svg"):
        media_type = "illustration"
    else:
        media_type = "photo"
    title = page.get("title", "")
    author = strip_html(
        metadata.get("Artist", {}).get("value")
        or metadata.get("Credit", {}).get("value")
        or "Unknown"
    )
    license_url = (
        metadata.get("LicenseUrl", {}).get("value")
        or LICENSE_URLS.get(license_name, "")
    )
    page_url = file_page(title)
    source_url = imageinfo.get("url") or imageinfo.get("thumburl") or page_url
    description = strip_html(metadata.get("ImageDescription", {}).get("value", ""))
    return {
        "poseId": pose_id,
        "type": media_type,
        "source": "wikimedia-commons",
        "fileTitle": title,
        "filePageUrl": page_url,
        "sourceUrl": source_url,
        "thumbUrl": imageinfo.get("thumburl", ""),
        "author": author,
        "license": license_name,
        "licenseUrl": license_url,
        "attributionText": (
            f'"{title}" by {author}, {license_name}, via Wikimedia Commons. '
            f"Source: {page_url}. Changes: resized thumbnail."
        ),
        "width": imageinfo.get("width"),
        "height": imageinfo.get("height"),
        "mimeType": imageinfo.get("mime", ""),
        "altText": description or title,
        "modelReleaseStatus": "unknown",
        "reviewStatus": "candidate",
        "notes": "Commons search candidate. Verify license, author, image quality, and model release before approval.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pose-id", required=True)
    parser.add_argument("--query", required=True)
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--output", type=Path, default=CANDIDATES)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    data = api({
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": args.query,
        "gsrnamespace": 6,
        "gsrlimit": args.limit,
        "prop": "imageinfo",
        "iiprop": "url|size|mime|sha1|extmetadata",
        "iiurlwidth": 1200,
    })
    pages = data.get("query", {}).get("pages", {})
    candidates = {}
    for page in pages.values():
        record = candidate_for(page, args.pose_id)
        if record:
            key = "commons-" + re.sub(r"[^a-z0-9]+", "-", record["fileTitle"].lower()).strip("-")
            candidates[key] = record

    if args.dry_run:
        print(json.dumps(candidates, indent=2, ensure_ascii=False))
        return
    if not candidates:
        print("no allowed-license candidates found", file=sys.stderr)
        raise SystemExit(1)
    existing = json.loads(args.output.read_text()) if args.output.is_file() else {
        "schemaVersion": "0.1.0",
        "candidates": {},
    }
    before = len(existing.get("candidates", {}))
    existing.setdefault("candidates", {}).update(candidates)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(existing, indent=2, ensure_ascii=False) + "\n")
    print(
        f"added {len(candidates)} candidate(s) for {args.pose_id} "
        f"({before} -> {len(existing['candidates'])})"
    )


if __name__ == "__main__":
    main()
