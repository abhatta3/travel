# Bhattacharya – Custom Travel Itineraries

A small, US-based travel itinerary studio operating from Ladera Ranch,
Orange County, California.

We help travelers plan custom trips using modern AI research tools, paired with
firsthand travel experience. Itineraries are delivered by email as a formatted
PDF with a USD budget and direct booking links.

Live website: **<https://abhatta3.github.io/travel/>**

---

## What We Do

1. **Brief** — The client submits a trip request via the website form or plain
   email to `mmt.trvl@gmail.com`.
2. **AI Drafting** — Research, routing, scheduling, and USD budget modeling are
   assembled into a structured first draft.
3. **Human Review** — Every day is reviewed line by line by an experienced
   traveler for pacing, realistic transit times, seasonal closures, and family
   suitability.
4. **Delivery** — Two documents arrive by email:
   - A designed **PDF** for reading, printing, or offline mobile use.
   - An editable **DOCX** so the traveler can customize and add their own notes.
   - One revision round is included.

---

## Site Architecture

The public site is intentionally lightweight, static, and dependency-free:

- `index.html` — Homepage: studio introduction, home office setup, AI + human review process, sample deliverables, and USD pricing philosophy.
- `request.html` — Trip request form, workflow explanation, and plain-email fallback.
- `privacy.html` — Plain-English privacy policy covering brief handling, AI tool usage, and data deletion rights.
- `404.html` — Custom error page matching the design language.
- `samples/` — Publicly downloadable sample deliverables:
  - `new-york-six-days.pdf` & `.docx` (US family week example)
  - `paris-swiss-alps-dublin-9-nights.pdf` & `.docx` (multi-city international family example)
- `assets/` — CSS and vanilla JavaScript.
- `tools/` — Python scripts to generate sample documents.
- `support.html` — Hidden support page kept in repository but excluded from GitHub Pages deployment.

---

## Generating Sample Documents

To rebuild the sample PDF and DOCX documents:

```bash
python3 tools/build_samples.py
```

Requires `reportlab` and `python-docx`.

---

## Contact & Studio Location

- **Email:** `mmt.trvl@gmail.com`
- **Location:** Ladera Ranch, California, USA
- **Currencies:** US Dollars ($)
