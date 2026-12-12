# Bhattacharya – Custom Travel Itineraries — travel itinerary website

A complete, static, multi-page website for a home-based custom travel itinerary
studio. No build step, no framework, no database.

- **Custom request page** (`request.html`) — the main action: a friendly form that
  composes an email to you.
- **Eleven itinerary guides** — the seven trips you asked for (Paris/Switzerland/
  Ireland, London, Vancouver, Cabo cruise, Italy, California + Vegas, and the US
  East Coast) plus four extra routes (Japan, Portugal, Kerala, Bali).
- **Pay what you wish** (`support.html`) — USD presets ($10 / $25 / $50) paid by
  PayPal to `mmt.trvl@gmail.com`, with an email fallback for other methods.
- **About, FAQ, privacy, 404, sitemap, robots, favicon.**

---

## Before launch: two placeholders to replace

1. **Domain** — the canonical links, Open Graph URLs, `sitemap.xml`, `robots.txt`
   and the JSON-LD currently use `https://abhatta3.github.io/travel`. That domain is
   a placeholder. Replace it everywhere once you have bought the real one.
2. **Payment** — `support.html` now sends people to PayPal at
   `mmt.trvl@gmail.com`. If you would rather use a PayPal.me handle, Zelle, Venmo
   or a bank transfer, edit that page. Never publish a payment handle you have
   not tested.

---

## 1. Look at it locally

```bash
cd ~/Sites/slow-compass
python3 -m http.server 8080
```

Open <http://localhost:8080>. (Double-clicking the HTML files also works, but a
local server is closer to real hosting.)

---

## 2. Publish it (free options)

**Lowest cost:** free hosting + the Gmail address you already have = **$0**. A
custom domain is the only real cost, roughly **$10–15 a year**. Start on a free
`*.github.io` or `*.pages.dev` address and add the domain later.

- **GitHub Pages** — free, reliable, no card required. Public repo. Easiest if you
  are already using GitHub.
- **Cloudflare Pages** — free, fast, generous limits; drag-and-drop upload works
  without Git. Requires a free Cloudflare account.
- **Netlify** — free tier is fine for this site; drag-and-drop is the simplest.
- **Vercel** — free hobby tier; more than this site needs.

Do not pay for website builders, databases or “unlimited” hosting. A static site
this size does not need any of it.

### Netlify — easiest
1. Go to [app.netlify.com/drop](https://app.netlify.com/drop).
2. Drag the whole `slow-compass` folder onto the page.
3. You get a live URL immediately (e.g. `slow-compass.netlify.app`).
4. In **Site settings → Domain management**, add your own domain later.

The included `netlify.toml` adds sensible security and cache headers.

### Cloudflare Pages
1. Create a free Cloudflare account.
2. **Workers & Pages → Create → Pages → Upload assets**.
3. Upload the folder. Add the custom domain under **Custom domains**.

### GitHub Pages
1. Create a repository and upload the contents of this folder.
2. **Settings → Pages → Deploy from a branch → main / root**.
3. The site appears at `https://username.github.io/repo/`. (GitHub Pages does not
   use `netlify.toml`; that file can be deleted for this option.)

### Vercel
Import the folder as a project, framework preset **Other**, no build command.


---

## 2b. Put it on GitHub

This folder is already a Git repository with an initial commit. The GitHub account
is **abhatta3**, but there is no website repository there yet, so create one first:

1. Go to <https://github.com/new>.
2. Name it **slow-compass** (or your business name), keep it **Public**, and do
   **not** add a README, licence or .gitignore.
3. Then, from this folder:

```bash
git remote add origin git@github.com:abhatta3/slow-compass.git
git push -u origin main
```

To publish it on GitHub Pages for free:
- Repository **Settings → Pages → Build and deployment → Deploy from a branch**.
- Branch **main**, folder **/ (root)**, save.
- The site appears at `https://abhatta3.github.io/slow-compass/` within a minute or two.

When the business repo is ready, either rename this repo or add the new remote and
push again. All links inside the site are relative, so it works from a subfolder.

If you would rather use `abhatta3.github.io` as the address, name the repository
exactly that. It will serve at `https://abhatta3.github.io/` and is a good temporary
home until the business domain is bought.

---

## 3. Before you share the link

A short, honest checklist.

### Brand and contact
- [ ] **Brand name.** Currently **Bhattacharya – Custom Travel Itineraries**, shown as a
      two-line text wordmark (no compass icon). To change it, search and replace
      `Bhattacharya – Custom Travel Itineraries` in all `.html` files, plus
      `favicon.svg`, `site.js` (`CONTACT.name`) and the JSON-LD in `index.html`.
- [ ] **Email.** Currently `mmt.trvl@gmail.com`. Replace it everywhere if it changes:
      ```bash
      grep -rl "mmt.trvl@gmail.com" . --include="*.html" --include="*.js" \
        | xargs sed -i '' 's/mmt.trvl@gmail.com/your@email.com/g'
      ```
      Also update `CONTACT.email` at the top of `assets/js/site.js`.
- [ ] **Owner name.** the owner appears in `about.html`, `privacy.html`
      and the JSON-LD in `index.html`.
- [ ] **Location.** Currently “Ladera Ranch, Orange County, California” (community only, no street address) in every footer.
- [ ] **Domain.** Buy one (Namecheap, Cloudflare, Porkbun) and connect it in your
      host. Add it to the `canonical`, Open Graph and `sitemap.xml` URLs.

### Address and phone — a privacy decision
**Do not publish your full home address.** For a home-based business it invites
spam, drop-ins and safety issues, and it isn't required on a website.

Recommended:
- Show **“Ladera Ranch, Orange County, California”** (already done) and “service worldwide”.
- If you need a real street address for trust or legal filings, use a **virtual
  office / mailbox** (UPS Store, iPostal1, Earth Class Mail) — roughly $10–$40 a
  month. That address can be published; your house stays private.
- If you register an LLC, a **registered agent** address is public anyway; use a
  commercial one rather than your home.
- Add the full address only where legally required (invoices, formal terms), not on
  the homepage.

For a phone number:
- **Email-only is completely fine** for this business model, and it matches the
  “plan by email” promise.
- If you want calls, get a **separate business number** — Google Voice (free US
  number) or OpenPhone — and never publish your personal cell.
- Set expectations: “Email is fastest; calls by appointment.” Optionally use a free
  Calendly link instead of a phone number.
- A WhatsApp Business number is useful if you expect international clients; keep it
  separate from your personal WhatsApp.

### Payments
The support page sends PayPal payments to `mmt.trvl@gmail.com` and offers an email
fallback for Zelle, Venmo or a bank transfer. Amounts are shown in USD; PayPal
converts other currencies automatically.

**An email address alone cannot receive money.** Before publishing, create a free
PayPal Business account using `mmt.trvl@gmail.com`, confirm the email, add your
name and business details, link a bank account or debit card for withdrawals, and
send yourself a small test payment. A PayPal.Me link or invoice is more reliable
for international cards than asking people to use “Send money”.

If most clients are in the US, you can add Venmo/Zelle later. If you serve Indian
clients too, add a UPI ID only after testing it on your own account.

### The request form
It uses a **mailto** flow: the visitor fills the form, presses send, their email app
opens with a pre-filled message, and they send it themselves. Benefits: zero
backend, no data storage, no privacy headache.

Trade-off: it requires an email app and feels slightly old-fashioned. When you're
ready, you can switch to a form service in about 10 minutes:

1. Create a free [Formspree](https://formspree.io) form (50 submissions/month free)
   or enable **Netlify Forms**.
2. In `request.html`, change the `<form>` tag to:
   ```html
   <form action="https://formspree.io/f/YOUR_ID" method="POST" data-request-form>
   ```
3. In `assets/js/site.js`, delete the `form.addEventListener("submit", ...)` block
   (the part under “Request form -> email draft”) so the browser submits normally.
4. Add a hidden `_subject` input if you want a nice subject line:
   ```html
   <input type="hidden" name="_subject" value="New itinerary request">
   ```
5. Formspree will email you each submission. You can reply directly.

Also update the copy near the submit button, which currently says the form opens
your email app.

### Real trips and photos
The seven new guides follow the trip list you gave us, but the photos are still
stock and a few details are placeholders. The four older guides are sample
content. Replace the photos and check every day against your own notes — especially
the California / US trips.

1. Put photos in `assets/img/photos/<trip-name>/` (see the README there).
2. Send me the trip details using `CONTENT.md` as the template.
3. We can add `usa-california.html` (or several US trip pages), swap the Unsplash
   images for yours, and update the home page and itinerary grid.

Until then, be aware the demo pages claim first-hand experience. Either replace
them before launch or add a small “sample itinerary” label so the site stays honest.

### Social preview and search
- [ ] Replace the `og:image` URLs with a photo of your own (1200×630 is ideal).
- [ ] Update `canonical` URLs and `sitemap.xml` after choosing a domain.
- [ ] Submit the sitemap in Google Search Console (free).
- [ ] Test the site on a phone and run Lighthouse in Chrome DevTools.

### Analytics (optional)
No trackers are included. If you want privacy-friendly stats, add
[Plausible](https://plausible.io) or [Fathom](https://usefathom.com) before
`</head>`. Avoid heavy ad pixels.

---

## 4. File map

```
slow-compass/
├── index.html            Home
├── request.html          Custom itinerary request / contact  ← main action
├── itineraries.html      All guides + filters
├── paris-switzerland-ireland.html
├── london.html
├── vancouver.html
├── cabo-cruise.html
├── italy-florence-pisa-venice.html
├── california-las-vegas.html
├── east-coast-dc-philly-nyc-boston-niagara.html
├── japan.html            Extra guide
├── portugal.html         Extra guide
├── kerala.html           Extra guide
├── bali.html             Extra guide
├── support.html          Pay what you wish
├── about.html            Story + FAQ
├── privacy.html          Plain-English privacy note
├── 404.html              Not found
├── favicon.svg
├── robots.txt
├── sitemap.xml
├── netlify.toml          Hosting headers
├── CONTENT.md            Template for your real trip details
├── tools/
│   └── build_trips.py    Regenerates the 7 new trip pages + itineraries.html
├── assets/
│   ├── css/style.css     All styles
│   ├── js/site.js        Nav, filters, reveal, copy, email form
│   └── img/photos/       Drop your real photos here
└── README.md
```

---

## 5. Design notes

- **Fonts:** Fraunces (display) + Instrument Sans (body), loaded from Google Fonts.
- **Photos:** Unsplash (free to use). Replace with your own for authenticity — it
  matters more than polish for a personal travel business.
- **Palette:** warm paper, deep green ink, terracotta accent, sage highlights.
- **Accessibility:** semantic landmarks, skip link, focus styles, labelled form
  fields, reduced-motion support, alt text on content images.
- **No JavaScript required** to read the site; JS adds the mobile menu, filters,
  copy buttons, reveal animations and the email composer.

## 6. A note on honesty

The demo itineraries are written as if from personal experience. That's the whole
selling point of the business — so either make them yours or label them clearly as
samples. The same goes for “prices checked late 2025”: update them when you review.
