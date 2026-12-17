#!/usr/bin/env python3
"""Turn a trip-request text into a finished client itinerary PDF.

Pipeline (always in a private, gitignored folder `requests/<slug>/`):

    request.txt   the pasted request email (source of truth)
    request.json  the same request, parsed into fields
    itinerary.json  structured itinerary content (AI-drafted, then editable)
    images/       openly licensed photos fetched from Wikimedia Commons
    <slug>.pdf    the finished PDF to attach to the reply email
    reply.txt     draft reply email (review, then send yourself)

Usage:

    # New request: paste/save the email text, then run
    python3 tools/build_itinerary.py path/to/request-email.txt

    # Or pipe it in
    pbpaste | python3 tools/build_itinerary.py -

    # Rebuild only (skip the AI step, reuse itinerary.json)
    python3 tools/build_itinerary.py requests/dubai-2026-12-15/request.txt --no-ai

    # Regenerate the AI draft from scratch
    python3 tools/build_itinerary.py requests/dubai-2026-12-15/request.txt --regenerate

Nothing is ever sent automatically. Review the PDF and reply.txt, then attach
the PDF to your own reply email. Requires `opencode` on PATH (or use --no-ai
and hand-write itinerary.json) and reportlab installed.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from itinerary_pdf import VENMO_URL, build_pdf  # noqa: E402
except ImportError as exc:
    raise SystemExit(
        f"Missing dependency ({exc}). Run inside the project venv:\n"
        "  python3 -m venv .venv && .venv/bin/pip install reportlab pillow\n"
        "  .venv/bin/python tools/build_itinerary.py ..."
    ) from exc

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
REQUESTS = ROOT / "requests"
# Free-tier models have small quotas; flint completed a full draft in testing.
# Override with --model (any provider you have connected works too).
DEFAULT_MODEL = "opencode/flint-v1.1-free"

LABELS = {
    "name": r"Name",
    "email": r"Email",
    "destination": r"Destination\(s\)|Destination|Where do you want to go",
    "travel_start": r"Travel start",
    "travel_end": r"Travel end",
    "travellers": r"Travellers|Travelers|Who is coming",
    "traveller_ages": r"Children's age|Traveller ages",
    "pace": r"Pace",
    "budget": r"Budget \(USD\)|Budget",
    "interests": r"Interests",
    "must_see": r"Must-see|Must see|Definitely include",
    "dietary": r"Dietary preferences|Food preferences|Dietary",
    "avoid": r"Anything to avoid|Avoid|Limitations",
    "notes": r"The details that matter|A little more|Anything else",
}

# Question text (normalised) -> field key, for Google-Form Responses copies
# and Sheet header rows, where headers don't always match LABELS exactly.
QUESTION_KEYS = {
    "your name": "name",
    "name": "name",
    "email": "email",
    "email address": "email",
    "where do you want to go": "destination",
    "destination(s)": "destination",
    "destination": "destination",
    "who is coming": "travellers",
    "travellers": "travellers",
    "travelers": "travellers",
    "children's age range": "traveller_ages",
    "children's ages": "traveller_ages",
    "travel start date": "travel_start",
    "travel start": "travel_start",
    "travel end date / return": "travel_end",
    "travel end date": "travel_end",
    "travel end": "travel_end",
    "preferred pace": "pace",
    "pace": "pace",
    "interests": "interests",
    "must-see — definitely include": "must_see",
    "must-see": "must_see",
    "must see": "must_see",
    "food preferences": "dietary",
    "dietary preferences": "dietary",
    "dietary": "dietary",
    "anything to avoid": "avoid",
    "the details that matter": "notes",
}


def _norm_question(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower().rstrip(":?").strip())


def _key_for_header(header: str) -> str | None:
    norm = _norm_question(header)
    if norm.startswith("budget"):
        return "budget"
    if norm in QUESTION_KEYS:
        return QUESTION_KEYS[norm]
    for key, label in LABELS.items():
        if re.search(label, header, flags=re.IGNORECASE):
            return key
    return None


def _normalise_date(value: str) -> str:
    value = value.strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%d/%m/%Y"):
        try:
            from datetime import datetime

            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            continue
    return value


def parse_request(text: str) -> dict:
    """Pull the trip fields out of a request in any common format.

    Handles: (1) website-form emails ("Label: value" lines), (2) copied
    Google Sheet rows (header row + data row, tab-separated), and
    (3) Google Form Responses-tab copies (question line, answer line, ...).
    """
    # Forwarded emails often quote each line with a leading "> ".
    text = re.sub(r"^>\s?", "", text, flags=re.MULTILINE)
    fields: dict[str, str] = {}
    for key, label in LABELS.items():
        m = re.search(rf"^(?:{label}):\s*(.+)$", text, flags=re.MULTILINE)
        fields[key] = m.group(1).strip() if m else ""

    # "A little more:" free-text block (website form) takes precedence for notes.
    m = re.search(
        r"A little more:\s*\n(.*?)(?:\nSent from the request form|\Z)",
        text,
        flags=re.DOTALL,
    )
    if m and m.group(1).strip():
        fields["notes"] = m.group(1).strip()

    if not fields.get("destination"):
        fields.update(_parse_tabular(text))
    if not fields.get("destination"):
        fields.update(_parse_question_answers(text))

    for key in ("travel_start", "travel_end"):
        if fields.get(key):
            fields[key] = _normalise_date(fields[key])

    fields["raw"] = text.strip()
    return fields


def _parse_tabular(text: str) -> dict:
    """Parse a copied Sheet block: header row + one data row (tab-separated)."""
    lines = [line for line in text.splitlines() if line.strip()]
    if len(lines) < 2 or lines[0].count("\t") < 3:
        return {}
    headers = lines[0].split("\t")
    values = lines[1].split("\t")
    out: dict[str, str] = {}
    for header, value in zip(headers, values):
        key = _key_for_header(header)
        if key and value.strip():
            out[key] = value.strip()
    return out


def _parse_question_answers(text: str) -> dict:
    """Parse alternating question/answer lines (Responses-tab copy)."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    out: dict[str, str] = {}
    i = 0
    while i < len(lines) - 1:
        key = QUESTION_KEYS.get(_norm_question(lines[i]))
        if key:
            out[key] = lines[i + 1]
            i += 2
        else:
            i += 1
    return out


def slugify_destination(destination: str, start: str) -> str:
    words = re.findall(r"[A-Za-z0-9]+", destination.lower())[:3]
    base = "-".join(words) or "trip"
    m = re.match(r"(\d{4}-\d{2}-\d{2})", start or "")
    return f"{base}-{m.group(1)}" if m else base


def duration_label(start: str, end: str) -> str:
    try:
        d1 = date.fromisoformat(start)
        d2 = date.fromisoformat(end)
    except ValueError:
        return ""
    days = (d2 - d1).days + 1
    nights = days - 1
    return f"{days} days / {nights} nights" if nights > 0 else f"{days} day"


SCHEMA_EXAMPLE = {
    "slug": "<folder slug>",
    "kicker": "Custom itinerary  ·  <Destination>",
    "title": "<Destination> in N Days",
    "subtitle": "One-line promise of the trip",
    "prepared_for": "<client full name>",
    "email": "mmt@bhattacharyatravel.com",
    "cover_note": "PREPARED  ·  <MONTH YEAR>",
    "facts": [
        ["Route", "<destination, country>"],
        ["Duration", "<computed from the dates>"],
        ["Season", "<month · typical temperatures>"],
        ["Party", "<group as stated in the request>"],
        ["Pace", "<pace as stated>"],
        ["Budget", "<on-the-ground budget band>"],
    ],
    "intro": "2-4 sentences: who this is for, the shape of the week, key constraints honoured.",
    "assumptions": [
        "5 assumptions: base/stays, arrival airport & transfers, meals, pacing for the group, what to book ahead.",
    ],
    "days": [
        {
            "n": "01",
            "title": "Day title",
            "base": "Where they sleep that night",
            "body": "Short narrative paragraph (3-5 sentences).",
            "plan": ["3-5 practical bullets: route, transit, anchors, meals.", "..."],
            "tip": "One honest, specific warning or trick for this day.",
        }
    ],
    "route_logic": ["4-5 bullets explaining why the days run in this order."],
    "cover": "cover.jpg",
    "images": [["cover.jpg", "Caption shown under the photo."]],
    "image_queries": [
        {
            "file": "cover.jpg",
            "query": "Search words for Wikimedia Commons",
            "title": "File:Exact Commons file title.jpg (optional, preferred when known)",
            "caption": "Same caption as in images.",
        }
    ],
    "budget": [["Label, e.g. Family room, 5 nights", 1500], ["...all amounts are integers in USD..."]],
    "budget_note": "What the total excludes and a reminder to confirm prices.",
    "book": ["What to book first, with how far ahead, one per line."],
    "booking": {
        "hotels": [["Google Hotels — <area, dates, party>", "https://www.google.com/travel/search?q=..."]],
        "flights": [["Google Flights — <route, dates>", "https://www.google.com/travel/flights?q=..."]],
        "attractions": [["<Attraction> — official tickets", "https://official-venue.example/tickets"]],
        "transport": {
            "metro": [["Official transit name", "https://official-site.example"]],
            "trains": [],
            "passes": [["<City pass / travel card name>", "https://official-pass.example"]],
        },
    },
    "notes": ["6-8 practical notes: transit passes, dress codes, child logistics, weather, safety."],
}


def build_prompt(fields: dict, slug: str) -> str:
    lines = [
        "You are drafting a custom travel itinerary for a small consultancy.",
        "Do NOT read any files or use any tools. Do NOT explore the folder. "
        "Using only the request text included below, return ONE JSON object — "
        "no markdown, no commentary, no code fences. Valid JSON only, starting "
        "with { and ending with }.",
        "",
        "Use exactly this shape (same keys, same nesting):",
        json.dumps(SCHEMA_EXAMPLE, indent=2),
        "",
        "Rules:",
        "- slug must be: " + slug,
        "- facts must be exactly 6 pairs, in the order shown. Duration must match the travel dates.",
        "- One days[] entry per calendar day of the trip. Days must be in chronological order "
        "and numbered '01', '02', '03' ... sequentially. Honour the stated pace, traveller group, "
        "children's ages, interests, budget band and every note the client wrote (including transport "
        "preferences such as public transport, and specific wishes such as a camel ride).",
        "- ROUTE FIDELITY: preserve the client's stop order and start/end points exactly as listed. "
        "Do not reorder stops, do not invent flights or activities from other trips, and do not import "
        "wishes that are not in the request. If the route starts and ends at the same home city, this "
        "is a self-drive loop: nights away = days - 1 and the final day drives home (no extra hotel "
        "night there). facts Duration must state nights (e.g. '7 days / 6 nights'), and the budget "
        "line items must sum inside the facts Budget band — check your arithmetic before answering.",
        "- Budget amounts are planning estimates in whole USD, total inside the client's stated band "
        "when a band is given. Excludes international flights unless the client asked otherwise.",
        "- VEGETARIAN ACCURACY: never label a seafood, meat or meat-broth dish as vegetarian. "
        "For example, risotto al nero di seppia is squid-ink seafood risotto, not vegetarian; "
        "use a genuinely vegetarian dish such as risi e bisi, pasta e fagioli or vegetable cicchetti instead.",
        "- HOTELS BY BUDGET: derive a nightly hotel allowance from the budget band (roughly 35-45% of "
        "the total budget divided by nights, adjusted for party size and season). In assumptions, name "
        "one primary neighbourhood to stay in plus one backup, the hotel tier/room type that fits that "
        "allowance, and the typical nightly range in USD. booking.hotels must include a Google Hotels "
        "search link prefilled with the area, exact travel dates and party size so the client sees live "
        "prices. Present every price as an estimate, never as a live quote.",
        "- MUST-SEE / DIETARY / AVOID (when present): treat 'must_see' as fixed anchors that must appear "
        "in the plan on open days; treat 'dietary' as a hard constraint for every food recommendation; "
        "treat 'avoid' as hard constraints too (e.g. no long drives, no early starts, no heights) — "
        "never schedule anything the client asked to avoid.",
        "- FOOD (when the client's Interests include Food, or dietary/food preferences are mentioned): weave destination specialties into the "
        "lunch/dinner bullets — name both vegetarian and non-vegetarian specialty dishes and 1-2 "
        "well-known places to try them, and add a 'Specialties to try' set of bullets to notes. If the "
        "client's notes state dietary restrictions (vegetarian, vegan, halal, allergies), honour them "
        "strictly and only name compliant specialties.",
        "- PUBLIC HOLIDAY CLOSURES: check national and religious public holidays on each exact date, not "
        "only weekly closing days. Italy: 25 and 26 December, 1 and 6 January, Easter Monday, 25 April, "
        "1 May, 2 June, 15 August, 1 November, 8 December. Vatican Museums: closed 25 and 26 December, "
        "1 and 6 January and most Sundays — open free on the last Sunday of the month, 09:00–14:00 "
        "(last entry about 12:30). US: 25 December, 1 January, Thanksgiving, 4 July, Labor Day. "
        "Never schedule a closed museum or attraction; when the only open day is a free or crowded day, say so honestly.",
        "- MUSEUMS & ATTRACTIONS OPENING DAYS: work out the weekday of every travel date. Check regular "
        "weekly closing days for every museum/attraction in the plan (many close Mondays, some "
        "Tuesdays) plus major holiday closures, and NEVER schedule a sight on its closed day — move it "
        "to an open day and explain the swap in that day's tip. booking.attractions must carry the "
        "official ticket/booking link for each major timed-entry attraction; omit a link rather than "
        "invent one. Also state in 'book' how far ahead tickets should be bought.",
        "- TRANSPORT: booking.transport must always include the official local transport authority "
        "and/or city pass site (use the 'metro' and/or 'passes' keys), and the arrival-day plan must "
        "name the airport-to-city route. If the client asked for public transport, build the day plans "
        "around named metro/tram/bus lines and the specific pass/card to buy.",
        "- Be specific and practical: real neighbourhoods, real transit lines/pass names, realistic times. "
        "Never invent prices as quotes — estimates only. Booking links must be real search/official URLs "
        "(Google Hotels search, Google Flights, official transit/tourism/venue sites); never fabricate deep links.",
        "- images: 6-8 entries. First file is the cover photo. image_queries must mirror images "
        "(same files and captions); prefer an exact Wikimedia Commons \"title\" (File:...) when you are "
        "confident it exists, otherwise give a short search \"query\".",
        "- Write in a warm, plain, professional voice. No superlatives, no invented credentials.",
        "",
        "CLIENT REQUEST FIELDS:",
        json.dumps({k: v for k, v in fields.items() if k != "raw"}, indent=2),
        "",
        "RAW REQUEST EMAIL:",
        fields.get("raw", ""),
    ]
    weekdays = weekday_map(fields)
    if weekdays:
        lines += [
            "",
            "Verified weekdays for these travel dates (use exactly these for opening-day checks):",
            "; ".join(weekdays) + ".",
        ]
    guests = party_size(fields)
    if guests:
        lines += [
            "",
            f"PARTY SIZE: {guests} travellers. Use exactly {guests} in every Google Hotels link label "
            f"and URL (e.g. 'party of {guests}' and '...{guests}+travellers'). Never invent a different party size.",
        ]
    return "\n".join(lines)


def party_size(fields: dict) -> int:
    """Infer the number of travellers from the brief for booking links."""
    text = (fields.get("travellers") or "").lower()
    ages = (fields.get("traveller_ages") or "").lower()
    if "just me" in text or "solo" in text:
        return 1
    if "two adults" in text or "couple" in text:
        return 2
    if "family" in text:
        # Two adults + two children is the standard family brief; mixed-age
        # notes (3–18 years) still point to a family of four.
        return 4
    if "3–4" in text or "3-4" in text:
        return 4
    if "5 or more" in text:
        return 5
    if "multigenerational" in text:
        return 6
    m = re.search(r"(\d+)\s*(?:adults|people|travell?ers|guests)", text)
    if m:
        return int(m.group(1))
    m = re.search(r"(\d+)\s*[–-]\s*(\d+)\s*years", ages)
    if m:
        return 4
    return 0


def weekday_map(fields: dict) -> list[str]:
    """'2026-12-27 = Sunday' for each date in the trip (max 31 days)."""
    try:
        start = date.fromisoformat(fields.get("travel_start", ""))
        end = date.fromisoformat(fields.get("travel_end", ""))
    except ValueError:
        return []
    out: list[str] = []
    current = start
    while current <= end and len(out) <= 31:
        out.append(f"{current.isoformat()} = {current.strftime('%A')}")
        current = date.fromordinal(current.toordinal() + 1)
    return out


def extract_json(text: str) -> dict:
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("No JSON object found in model output.")
    return json.loads(text[start : end + 1])


def validate_itinerary(data: dict, images_dir: Path, fields: dict | None = None) -> tuple[list[str], list[str]]:
    """Return (errors that block rendering, warnings worth a human look)."""
    errors: list[str] = []
    warnings: list[str] = []
    required = [
        "slug", "kicker", "title", "subtitle", "prepared_for", "facts", "intro",
        "assumptions", "days", "images", "budget", "budget_note", "book", "notes", "cover",
    ]
    for key in required:
        if key not in data:
            errors.append(f"missing key: {key}")
    for label, value in data.get("facts", []):
        if not isinstance(value, str) or not value.strip():
            errors.append(f"empty fact value: {label}")
    for day in data.get("days", []):
        for key in ("n", "title", "base", "body", "plan", "tip"):
            if key not in day:
                errors.append(f"day {day.get('n', '?')} missing: {key}")
    for label, amount in data.get("budget", []):
        if not isinstance(amount, (int, float)):
            errors.append(f"budget amount not numeric: {label} = {amount!r}")
    for filename, _caption in data.get("images", []):
        if not (images_dir / filename).exists():
            errors.append(f"image not downloaded yet: {filename}")

    # --- Soft warnings: the draft renders, but a human should check these. ---
    booking = data.get("booking") or {}
    transport = booking.get("transport") or {}
    day_text = " ".join(
        f"{day.get('body', '')} {' '.join(day.get('plan', []))} {day.get('tip', '')}"
        for day in data.get("days", [])
    ).lower()
    notes_text = " ".join(data.get("notes", [])).lower()

    if not booking.get("hotels"):
        warnings.append("no hotel search link (booking.hotels) — add a Google Hotels link for the stay area/dates")
    if any(word in day_text for word in ("museum", "palace", "cathedral", "mosque", "tower", "gallery")) \
            and not booking.get("attractions"):
        warnings.append("days mention museums/attractions but booking.attractions has no official ticket links")
    if not any(transport.values()):
        warnings.append("no local transport links (booking.transport) — add the official metro/pass site")
    # Budget arithmetic vs the band stated in facts (catches AI drafts whose
    # line items don't sum inside their own stated range).
    amounts = [a for _l, a in data.get("budget", []) if isinstance(a, (int, float))]
    band_text = str(dict(data.get("facts", [])).get("Budget", ""))
    # Bands appear as "$5,000–$6,500", "$8,000–10,000" (second $ optional) or "Under $3,000".
    band_nums = [
        int(x.replace(",", ""))
        for x in re.findall(r"[\d][\d,]*", band_text)
        if int(x.replace(",", "")) >= 100
    ]
    if amounts and band_nums:
        total = int(sum(amounts))
        if len(band_nums) >= 2 and not min(band_nums) <= total <= max(band_nums):
            warnings.append(f"budget line items sum to ${total:,}, outside the facts band ({band_text})")
        elif "under" in band_text.lower() and total > band_nums[0]:
            warnings.append(f"budget line items sum to ${total:,}, above the facts band ({band_text})")

    # Catch hotel links prefilled with a party size that differs from the brief.
    guests = party_size(fields or {})
    if guests and booking.get("hotels"):
        for label, url in booking["hotels"]:
            m = re.search(r"(\d+)\s*\+?\s*travell?ers|\bparty of\s*(\d+)", f"{label} {url}", flags=re.I)
            if m:
                stated = int(m.group(1) or m.group(2))
                if stated != guests:
                    warnings.append(
                        f"hotel link says party of {stated}, but the brief implies {guests} travellers"
                    )

    food_minded = bool(fields) and (
        "food" in (fields.get("interests") or "").lower()
        or bool((fields.get("dietary") or "").strip())
    )
    if food_minded:
        food_text = day_text + " " + notes_text
        if not any(word in food_text for word in ("specialt", "signature dish", "vegetarian", "non-veg", "cuisine")):
            warnings.append("Food interest selected but no specialty dishes (veg/non-veg) found — add specialties")

    return errors, warnings


def generate_itinerary(fields: dict, slug: str, folder: Path, model: str) -> dict:
    prompt = build_prompt(fields, slug)
    print(f"Drafting with {model} … (this can take a minute)")
    try:
        proc = subprocess.run(
            ["opencode", "run", "--archived", "--auto", "-m", model, prompt],
            cwd=folder, capture_output=True, text=True, timeout=900,
        )
    except FileNotFoundError:
        raise SystemExit("opencode not found on PATH. Install it, or hand-write "
                         "itinerary.json and rerun with --no-ai.")
    except subprocess.TimeoutExpired:
        raise SystemExit("AI draft timed out. Rerun, or hand-write itinerary.json with --no-ai.")

    output = proc.stdout or ""
    try:
        data = extract_json(output)
    except (ValueError, json.JSONDecodeError) as exc:
        raw_path = folder / "itinerary.raw.txt"
        raw_path.write_text(output + "\n\nSTDERR:\n" + (proc.stderr or ""))
        raise SystemExit(f"Could not parse AI output ({exc}). Raw output saved to {raw_path}. "
                         "Edit/fix it, save as itinerary.json, rerun with --no-ai.")

    data["slug"] = slug
    if not data.get("cover") and data.get("images"):
        data["cover"] = data["images"][0][0]
    data.setdefault("email", "mmt@bhattacharyatravel.com")
    if not data.get("image_credits"):
        data["image_credits"] = []
    out = folder / "itinerary.json"
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {out.relative_to(ROOT)}")
    return data


def fetch_images(itinerary_path: Path, force: bool) -> None:
    cmd = [sys.executable, str(TOOLS / "fetch_images.py")]
    if force:
        cmd.append("--force")
    cmd.append(str(itinerary_path))
    print("Fetching photos …")
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=600)
    print(proc.stdout.strip())
    if proc.returncode != 0:
        print(proc.stderr.strip(), file=sys.stderr)


def optimize_images(images_dir: Path, max_px: int = 1400, quality: int = 82) -> None:
    """Downscale fetched photos so the PDF stays email-friendly (< ~2 MB)."""
    try:
        from PIL import Image
    except ImportError:
        print("Pillow not installed — skipping image optimization (PDF may be large).")
        return
    for path in sorted(images_dir.iterdir()):
        if path.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
            continue
        with Image.open(path) as img:
            img = img.convert("RGB")
            img.thumbnail((max_px, max_px))
            tmp = path.with_suffix(".tmp.jpg")
            img.save(tmp, "JPEG", quality=quality, optimize=True)
        tmp.replace(path.with_suffix(".jpg"))
        if path.suffix.lower() != ".jpg":
            path.unlink(missing_ok=True)
    print("Optimized images.")


def _friendly_date(value: str) -> str:
    try:
        d = date.fromisoformat(value)
    except ValueError:
        return value
    return f"{d.strftime('%B')} {d.day}, {d.year}"


def write_reply(folder: Path, fields: dict, data: dict, pdf_name: str) -> Path:
    name = fields.get("name", "there").strip()
    first = name.split()[0] if name else "there"
    # Use the itinerary title, not the raw request text (which may contain
    # typos or a long multi-stop list).
    dest = data.get("title") or fields.get("destination", "your trip")
    start = fields.get("travel_start", "")
    end = fields.get("travel_end", "")
    dates = ""
    if start and end:
        dates = f" ({_friendly_date(start)} – {_friendly_date(end)})"
    elif start:
        dates = f" ({_friendly_date(start)})"
    body = f"""To: {fields.get('email', '')}
Subject: Your custom itinerary + quick feedback note
Attachment: {pdf_name}

Hi {first},

It was a pleasure putting together your custom travel plan and hotel/booking options for {dest}{dates}. If anything needs a tweak before you book, just reply directly to this email.

If you found the plan useful, an optional tip via Venmo is always appreciated (never required): {VENMO_URL}
The PDF includes a scannable QR code for the same link.

Warmly,
Bhattacharya – Custom Travel Itineraries
mmt@bhattacharyatravel.com
"""
    path = folder / "reply.txt"
    path.write_text(body)
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input", nargs="?", default="-",
                        help="Request email .txt file, or - (default) to read stdin.")
    parser.add_argument("--slug", help="Folder slug (default: derived from destination + start date).")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"AI model (default: {DEFAULT_MODEL}).")
    parser.add_argument("--no-ai", action="store_true", help="Skip AI drafting; use existing itinerary.json.")
    parser.add_argument("--regenerate", action="store_true", help="Regenerate itinerary.json even if it exists.")
    parser.add_argument("--force-images", action="store_true", help="Re-download photos.")
    parser.add_argument("--skip-images", action="store_true", help="Do not fetch photos.")
    args = parser.parse_args()

    if args.input == "-":
        text = sys.stdin.read()
        source = None
    else:
        source = Path(args.input).resolve()
        text = source.read_text()

    if not text.strip():
        print("Empty request text. Paste the request email or pass a .txt file.", file=sys.stderr)
        return 1

    fields = parse_request(text)
    slug = args.slug or slugify_destination(fields.get("destination", ""), fields.get("travel_start", ""))

    # A request file already inside requests/<folder>/ keeps that folder (and
    # its slug), whatever the destination text looks like — deriving a fresh
    # slug from a typo'd destination would silently fork the request.
    if source is not None and source.parent.parent == REQUESTS:
        folder = source.parent
        slug = source.parent.name
    else:
        folder = REQUESTS / slug
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "request.txt").write_text(text.strip() + "\n")
    (folder / "request.json").write_text(
        json.dumps({k: v for k, v in fields.items() if k != "raw"}, indent=2, ensure_ascii=False) + "\n"
    )
    print(f"Request: {folder.relative_to(ROOT)}  (destination: {fields.get('destination') or '?'})")

    itinerary_path = folder / "itinerary.json"
    if not args.no_ai and (args.regenerate or not itinerary_path.exists()):
        data = generate_itinerary(fields, slug, folder, args.model)
    elif itinerary_path.exists():
        data = json.loads(itinerary_path.read_text())
        if not data.get("cover") and data.get("images"):
            data["cover"] = data["images"][0][0]
            itinerary_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        print("Using existing itinerary.json (add --regenerate to redraft).")
    else:
        print("No itinerary.json yet. Hand-write one in that folder (see tools/build_samples.py "
              "for the shape), then rerun with --no-ai.", file=sys.stderr)
        return 1

    # Day labels always follow chronological list order.
    for i, day in enumerate(data.get("days", []), 1):
        day["n"] = f"{i:02d}"
    itinerary_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")

    folder.joinpath("images").mkdir(exist_ok=True)
    if not args.skip_images:
        fetch_images(itinerary_path, args.force_images)
        data = json.loads(itinerary_path.read_text())  # credits may have been written back
        if not data.get("cover") and data.get("images"):
            data["cover"] = data["images"][0][0]
    optimize_images(folder / "images")

    errors, warnings = validate_itinerary(data, folder / "images", fields)
    if warnings:
        print("Draft warnings (review before sending):")
        for warn in warnings:
            print(f"  ! {warn}")
    if errors:
        print("Itinerary needs fixes before rendering:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 2

    pdf_path = build_pdf(
        data, out_dir=folder, images_dir=folder / "images", sample=False, request=fields
    )
    reply_path = write_reply(folder, fields, data, pdf_path.name)

    total = sum(int(a) for _l, a in data.get("budget", []))
    print(f"\nDone.")
    print(f"  PDF:   {pdf_path.relative_to(ROOT)}  ({pdf_path.stat().st_size // 1024} KB, budget total ${total:,})")
    print(f"  Reply: {reply_path.relative_to(ROOT)}")
    print("Review the PDF, then attach it to the reply and send from your own email.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
