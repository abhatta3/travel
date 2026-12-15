#!/usr/bin/env python3
"""Download openly licensed photos for an itinerary from Wikimedia Commons.

An itinerary JSON can carry an `image_queries` list:

    "image_queries": [
        {"file": "cover.jpg", "query": "Dubai skyline Burj Khalifa", "caption": "..."},
        ...
    ]

Run:

    python3 tools/fetch_images.py requests/<slug>/itinerary.json

Existing files are left alone unless --force is given. Attribution is written
back into the JSON under `image_credits`.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://commons.wikimedia.org/w/api.php"
UA = "BhattacharyaTravelItinerary/1.0 (mmt@bhattacharyatravel.com)"

ALLOWED_LICENSES = (
    "cc0", "public domain", "pd-", "cc by 2", "cc by 3", "cc by 4",
    "cc by-sa 2", "cc by-sa 3", "cc by-sa 4",
)
ALLOWED_MIME = ("image/jpeg", "image/png", "image/webp")


def api(params: dict) -> dict:
    params = {**params, "format": "json", "formatversion": "2"}
    url = API + "?" + urllib.parse.urlencode(params)
    # Commons throttles burst traffic (429 / empty search results). Retry
    # with backoff instead of treating a transient empty response as "no photo".
    last_exc: Exception | None = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.load(resp)
            if params.get("generator") == "search" and not data.get("query", {}).get("pages"):
                raise ConnectionError("empty search result (likely throttled)")
            return data
        except (urllib.error.URLError, ConnectionError, TimeoutError) as exc:
            last_exc = exc
            if attempt < 3:
                time.sleep(2 * (attempt + 1) * (attempt + 1))
    raise RuntimeError(f"Commons API failed after retries: {last_exc}")


def search_photos(query: str, limit: int = 12) -> list[dict]:
    data = api({
        "action": "query",
        "generator": "search",
        "gsrsearch": f"{query} filetype:bitmap",
        "gsrnamespace": "6",
        "gsrlimit": str(limit),
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": "1800",
    })
    pages = data.get("query", {}).get("pages", [])
    return pages


def photo_by_title(title: str) -> dict | None:
    data = api({
        "action": "query",
        "titles": title,
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": "1800",
    })
    pages = data.get("query", {}).get("pages", [])
    return pages[0] if pages else None


def license_name(info: dict) -> str:
    meta = info.get("extmetadata", {})
    return str(meta.get("LicenseShortName", {}).get("value", "")).strip()


def artist(info: dict) -> str:
    meta = info.get("extmetadata", {})
    raw = str(meta.get("Artist", {}).get("value", "")).strip()
    return re.sub(r"<[^>]+>", "", raw).strip()


def pick(pages: list[dict]) -> dict | None:
    for page in pages:
        infos = page.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        lic = license_name(info).lower()
        if info.get("mime") not in ALLOWED_MIME:
            continue
        if info.get("width", 0) < 1200:
            continue
        if not any(token in lic for token in ALLOWED_LICENSES):
            continue
        if "non-free" in lic or "fair use" in lic:
            continue
        if not info.get("thumburl"):
            continue
        return page
    return None


def download(url: str, target: Path) -> None:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as resp:
        target.write_bytes(resp.read())


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("itinerary", type=Path)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    data = json.loads(args.itinerary.read_text())
    images_dir = args.itinerary.parent / "images"
    images_dir.mkdir(parents=True, exist_ok=True)

    queries = data.get("image_queries") or []
    if not queries:
        print("No image_queries in itinerary JSON.", file=sys.stderr)
        return 1

    credits = []
    for item in queries:
        target = images_dir / item["file"]
        caption = item.get("caption", "")
        if target.exists() and not args.force:
            print(f"kept    {target.name}")
            continue

        if item.get("title"):
            page = photo_by_title(item["title"])
            if page is not None:
                page = pick([page])
        else:
            page = pick(search_photos(item["query"]))

        if page is None:
            label = item.get("title") or item["query"]
            print(f"MISS    {label} (no usable licensed photo)", file=sys.stderr)
            continue

        info = page["imageinfo"][0]
        download(info["thumburl"], target)
        lic = license_name(info)
        who = artist(info) or "Wikimedia Commons contributor"
        credits.append({
            "file": target.name,
            "caption": caption,
            "title": page.get("title", ""),
            "artist": who,
            "license": lic,
            "source": info.get("descriptionurl", ""),
        })
        print(f"fetched {target.name}  <-  {page.get('title')}  [{lic}]")

    if credits:
        existing = {c["file"]: c for c in data.get("image_credits", [])}
        existing.update({c["file"]: c for c in credits})
        data["image_credits"] = list(existing.values())
        args.itinerary.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
