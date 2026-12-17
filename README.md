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
   email to `mmt@bhattacharyatravel.com`.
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
  - `paris-swiss-alps-dublin-11-nights.pdf` (multi-city international family example, including Mt Titlis and Zermatt/Gornergrat)
  - `dubai-six-days.pdf` (family with young child, public-transport-first example, with a kunafa stop at Al Hallab in The Dubai Mall)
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
| `<slug>.pdf` | Finished PDF, including the optional Venmo tip block with QR code |
| `reply.txt` | Draft reply email from the reusable `write_reply` template (includes the Venmo tip link) — review, then send yourself |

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

- **The client's request, up front** — the brief page shows a table of every
  detail submitted in the request form (dates, travellers, ages, pace,
  budget, interests, must-see, dietary, avoid, notes) before the day-by-day
  plan. The public samples carry the same table with illustrative details.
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

## Website Request Form (Google Form)

The request page is wired for a hosted Google Form. The form must be created
in the Google account that owns `mmt.trvl@gmail.com` (so response
notifications land in that inbox). Until the form URL is activated (Step 4),
the built-in email form on `request.html` remains live.

### Step 1 — Create the form

1. Go to [forms.google.com](https://forms.google.com) signed in as the
   `mmt.trvl@gmail.com` Google account → Blank form.
2. Title: `Trip brief — Bhattacharya Custom Travel Itineraries`
3. Description: `Tell us the trip and we will reply within two to seven business days with your trip plan.`

### Step 2 — Add these questions (same options as the website form)

| # | Question | Type | Required | Options |
|---|---|---|---|---|
| 1 | Your name | Short answer | Yes | — |
| 2 | Email | Short answer | Yes | — |
| 3 | Where do you want to go? | Short answer | Yes | e.g. “New York in April, or Paris + the Swiss Alps + Dublin” |
| 4 | Who is coming? | Dropdown | — | Just me · Two adults · Family with young children · Family with teenagers · 3–4 adults · 5 or more people · Multigenerational group |
| 5 | Children's age range | Dropdown | — | Not specified · Under 5 years · 5–10 years · 11–15 years · 16–18 years · 19+ years · Mixed ages (various) |
| 6 | Travel start date | Date | — | — |
| 7 | Travel end date / return | Date | — | — |
| 8 | Preferred pace | Dropdown | — | Slow — long stays, few moves · Balanced — busy and quiet days · Packed — see as much as possible · Not sure — help us find it |
| 9 | Budget — price range for the group (USD) | Dropdown | — | Not sure yet · Under $3,000 · $3,000–$6,000 · $6,000–$10,000 · $10,000–$15,000 · $15,000+ |
| 10 | Interests | Checkboxes | — | Food & markets · Art & museums · History & architecture · Nature & hiking · Beaches & water · Trains & scenic rail · Road trips · Slow days & cafés · Theme parks · Sports & events · Shopping |
| 11 | The details that matter | Paragraph | — | Dietary needs, mobility, anything essential |

### Step 3 — Notifications to the inbox

- Settings (gear) → **Collect email addresses** on; **Responses → “Get email
  notifications for new responses”** on. Every submission then emails
  `mmt.trvl@gmail.com` automatically.
- Optional: link a Google Sheet (Responses tab) as the submission log.

### Step 4 — Activate on the website

Send the developer the form’s **viewform** URL (Send button → link icon).
It is pasted into `GOOGLE_FORM_URL` in `assets/js/site.js`; the request page
then hides the email form and shows the embedded Google Form (with an
“open in a new tab” button as fallback). At the same time, update the
“How the email submission works” steps on `request.html` to describe the
Google Form instead of email-app wording.

Note: the website now uses the business-domain address
`mmt@bhattacharyatravel.com` (forwards into the `mmt.trvl@gmail.com`
inbox — see next section). The Google Form stays owned by the
`mmt.trvl@gmail.com` Google account; its notifications land in that same
inbox, so no form change is needed.

### Business-domain email via Cloudflare forwarding (free)

The domain (`bhattacharyatravel.com`) is already on Cloudflare DNS, so
**Cloudflare Email Routing** can forward a custom address to
`mmt.trvl@gmail.com` at no cost. GitHub Pages records (A/CNAME) are
unaffected — email uses separate MX/TXT records.

1. Cloudflare dashboard → `bhattacharyatravel.com` → **Email → Email
   Routing** → enable it.
2. **Custom addresses → Create**: `mmt@bhattacharyatravel.com`
   (recommended; `hello@` also works) → destination `mmt.trvl@gmail.com`.
3. Open the verification email Cloudflare sends to `mmt.trvl@gmail.com`
   (check Spam) and click **Verify**.
4. Accept Cloudflare’s one-click **automatic DNS records** (MX
   `route1/2/3.mx.cloudflare.net` + SPF TXT). Wait a few minutes, then test
   by sending mail to the new address from another account — it should
   arrive in the Gmail inbox.
5. Optional later: Gmail **Send mail as** for the domain address needs an
   SMTP mailbox (Zoho free tier or Google Workspace) — forwarding alone
   receives at the domain address but replies still show
   `mmt.trvl@gmail.com`. The Google Form does **not** need to change: keep
   it owned by the `mmt.trvl@gmail.com` Google account and its notifications
   keep arriving in the same inbox.
6. Website switch (**done Dec 2026**): `mmt.trvl@gmail.com` was replaced
   with `mmt@bhattacharyatravel.com` across `index.html`, `request.html`,
   `privacy.html`, `tips.html`, `assets/js/site.js`, and the PDF generator
   defaults (`tools/itinerary_pdf.py`, `tools/build_itinerary.py`).
   Form-response notifications are unaffected (they go to the form owner’s
   inbox, which the domain address forwards into).

---

## Contact & Studio Location

- **Email:** `mmt@bhattacharyatravel.com` (forwards to the studio Gmail inbox)
- **Location:** Ladera Ranch, California, USA
- **Currencies:** US Dollars ($)
