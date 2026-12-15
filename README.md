# Bhattacharya – Custom Travel Itineraries

A small, US-based travel itinerary studio operating from Ladera Ranch,
Orange County, California.

We help travelers plan custom trips using modern AI research tools, paired with
firsthand travel experience. Itineraries are delivered by email as a formatted
PDF with a USD budget and direct booking links.

Live website: **<https://bhattacharyatravel.com/>**

---

## What We Do

1. **Brief** — The client submits a trip request via the website form or plain
   email to `mmt.trvl@gmail.com`.
2. **AI Drafting** — Research, routing, scheduling, and USD budget modeling are
   assembled into a structured first draft.
3. **Human Review** — Every day is reviewed line by line by an experienced
   traveler for pacing, realistic transit times, seasonal closures, and family
   suitability.
4. **Delivery** — A designed **PDF** arrives by email, with one revision round
   included. It is built for reading, printing, or offline mobile use.

---

## Site Architecture

The public site is intentionally lightweight, static, and dependency-free:

- `index.html` — Homepage: studio introduction, home office setup, AI + human review process, sample deliverables, and USD pricing philosophy.
- `request.html` — Trip request form, workflow explanation, and plain-email fallback.
- `privacy.html` — Plain-English privacy policy covering brief handling, AI tool usage, and data deletion rights.
- `404.html` — Custom error page matching the design language.
- `samples/` — Publicly downloadable sample deliverables:
  - `new-york-six-days.pdf` (US family week example)
  - `paris-swiss-alps-dublin-9-nights.pdf` (multi-city international family example)
- `assets/` — CSS and vanilla JavaScript.
- `tools/` — Python scripts to generate sample documents and private client itineraries.

---

## Generating Sample Documents

To rebuild the sample PDF documents:

```bash
python3 tools/build_samples.py
```

Requires `reportlab`.

---

## Client Requests (private)

Real requests live in `requests/<slug>/` — gitignored and never published.
Everything needed to reproduce a finished PDF stays in that folder:
`request.txt`, parsed `request.json`, `itinerary.json`, `images/`, the PDF,
and a drafted `reply.txt`.

```bash
python3 -m venv .venv && .venv/bin/pip install reportlab pillow

# Save or paste the client's request email as a .txt, then:
.venv/bin/python tools/build_itinerary.py path/to/request.txt

# Review/edit requests/<slug>/itinerary.json, then rebuild without re-drafting:
.venv/bin/python tools/build_itinerary.py requests/<slug>/request.txt --no-ai
```

The pipeline parses the request fields, drafts `itinerary.json` with AI
(`opencode run`, override with `--model`), fetches openly licensed photos
from Wikimedia Commons, and renders the PDF with the same layout as the
samples. Nothing is sent automatically — review the PDF, adjust `reply.txt`,
attach the PDF, and send from Gmail.

---

## Contact & Studio Location

- **Email:** `mmt.trvl@gmail.com`
- **Location:** Ladera Ranch, California, USA
- **Currencies:** US Dollars ($)
