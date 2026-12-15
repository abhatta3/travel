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
  - `dubai-six-days.pdf` (family with young child, public-transport-first example)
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

## Client PDF Workflow (private)

Real client requests are turned into PDFs by `tools/build_itinerary.py`.
Everything for one trip lives in `requests/<slug>/` — gitignored, never
published, and enough to reproduce that client's PDF exactly:

| File | What it is |
|---|---|
| `request.txt` | The client's request email, saved verbatim (source of truth) |
| `request.json` | The same request, parsed into fields |
| `itinerary.json` | Structured itinerary content — AI-drafted, then hand-edited by you |
| `images/` | Openly licensed photos fetched from Wikimedia Commons |
| `<slug>.pdf` | The finished PDF to attach to the reply email |
| `reply.txt` | Draft reply email — edit, then send yourself |

### One-time setup

```bash
cd Sites/slow-compass
python3 -m venv .venv
.venv/bin/pip install reportlab pillow
```

Also install [OpenCode](https://opencode.ai) (`opencode` on your PATH) for the
AI drafting step, or connect any provider inside OpenCode. To skip AI entirely
and hand-write `itinerary.json`, use `--no-ai` (see below).

### For each new request

**Step 1 — Save the request email as a text file.**
Copy the client's email into any `.txt` file, e.g. `~/Desktop/dubai-request.txt`.
Or pipe your clipboard straight in (Step 2 works with `-`).

**Step 2 — Run the pipeline.**

```bash
.venv/bin/python tools/build_itinerary.py ~/Desktop/dubai-request.txt
# or: pbpaste | .venv/bin/python tools/build_itinerary.py -
```

This creates `requests/<slug>/` (slug = destination + travel-start date),
parses the request fields, drafts `itinerary.json` with AI, fetches licensed
photos for every `image_queries` entry, optimizes them, renders the PDF, and
writes the `reply.txt` draft. If a photo or field is missing, it stops and
lists exactly what needs fixing instead of producing a broken PDF.

**Step 3 — Review `requests/<slug>/itinerary.json` (the human-review step).**
Check: day count matches the travel dates, pace and interests are honoured,
budget total sits inside the client's band, transit advice is realistic, and
every photo query found the right place (fix the `query`/`title` or swap the
`file` name if a miss is reported). Edit values directly in the JSON.

**Step 4 — Rebuild the PDF after edits (no new AI draft).**

```bash
.venv/bin/python tools/build_itinerary.py requests/<slug>/request.txt --no-ai
```

**Step 5 — Review the PDF and the reply.**
Open `requests/<slug>/<slug>.pdf` and skim every page. Adjust wording in
`reply.txt`.

**Step 6 — Send it yourself.**
Attach the PDF to `reply.txt` in Gmail and press send. Nothing is ever sent
automatically by the script.

### What the draft includes

The AI prompt instructs the draft to cover four things automatically
(verified on a Rome test request):

- **Where to stay, sized to the budget** — a nightly hotel allowance is
  derived from the client's budget range; the draft names a primary stay
  area plus a backup, the hotel tier that fits, and a Google Hotels search
  link prefilled with dates and party size for live prices.
- **Specialty foods (when Food is selected)** — vegetarian *and*
  non-vegetarian local specialties are woven into the day plans, respecting
  any dietary restrictions in the client's notes.
- **Museums/attractions on open days** — the weekday of every travel date is
  worked out and regular closing days (e.g. Monday museum closures) are
  avoided, with the swap explained; official ticket links are collected
  under “Attractions & tickets” in the PDF.
- **Official local transport** — the city's transport authority/pass site
  (metro, tram, travel card) is always included, plus the
  airport-to-city route in the arrival-day plan.

If a draft forgets any of these, the script prints a warning (it still
renders) so the human review in Step 3 can catch and fix it.

### Useful options

| Flag | Effect |
|---|---|
| `--model <provider/model>` | Choose the AI model (`opencode run` format). Default: `opencode/flint-v1.1-free` |
| `--regenerate` | Throw away `itinerary.json` and draft again with AI |
| `--no-ai` | Skip drafting; render the existing `itinerary.json` |
| `--force-images` | Re-download photos instead of reusing `images/` |
| `--skip-images` | Do not fetch photos (reuse whatever is in `images/`) |
| `--slug <name>` | Override the derived folder slug |

### If the AI step fails

- **Quota/usage limit:** wait and rerun, pass a different `--model`, or
  hand-write `itinerary.json` (copy the shape from `tools/build_samples.py`)
  and rerun with `--no-ai`.
- **Unparseable output:** the raw model reply is saved as
  `itinerary.raw.txt` in the request folder — fix it into valid JSON, rename
  to `itinerary.json`, rerun with `--no-ai`.

### Worked example (built-in test)

`requests/dubai-2026-12-15/` contains a complete finished example — request,
draft, photos, PDF, and reply draft — produced by exactly this workflow.

---

## Contact & Studio Location

- **Email:** `mmt.trvl@gmail.com`
- **Location:** Ladera Ranch, California, USA
- **Currencies:** US Dollars ($)
