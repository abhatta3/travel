# Slow Compass — travel itinerary website

A complete, static, multi-page website for a home-based custom travel itinerary
studio. No build step, no framework, no database.

- **Custom request page** (`request.html`) — the main action: a friendly form that
  composes an email to you.
- **Itinerary guides** — four full demo guides (Japan, Portugal, Kerala, Bali) plus
  coming-soon cards.
- **Pay what you wish** (`support.html`) — UPI and PayPal, with preset amounts.
- **About, FAQ, privacy, 404, sitemap, robots, favicon.**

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

## 3. Before you share the link

A short, honest checklist.

### Brand and contact
- [ ] **Brand name.** Currently **Slow Compass**. To change it, search and replace
      `Slow Compass` / `Slow <em>Compass</em>` in all `.html` files, plus
      `favicon.svg`, `site.js` (`CONTACT.name`) and the JSON-LD in `index.html`.
- [ ] **Email.** Currently `hello@slowcompass.travel` (a placeholder). Replace it
      everywhere:
      ```bash
      grep -rl "hello@slowcompass.travel" . --include="*.html" --include="*.js" \
        | xargs sed -i '' 's/hello@slowcompass.travel/your@email.com/g'
      ```
      Also update `CONTACT.email` at the top of `assets/js/site.js`.
- [ ] **Owner name.** the owner appears in `about.html`, `privacy.html`
      and the JSON-LD in `index.html`.
- [ ] **Location.** Currently “Ladera Ranch, California” (city only) in every footer.
- [ ] **Domain.** Buy one (Namecheap, Cloudflare, Porkbun) and connect it in your
      host. Add it to the `canonical`, Open Graph and `sitemap.xml` URLs.

### Address and phone — a privacy decision
**Do not publish your full home address.** For a home-based business it invites
spam, drop-ins and safety issues, and it isn't required on a website.

Recommended:
- Show **“Ladera Ranch, California”** (already done) and “service worldwide”.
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
The support page currently uses placeholders:
- UPI: `slowcompass@upi` (in `support.html`)
- PayPal: `https://paypal.me/slowcompass`

Replace both with your real details **before publishing**. If most clients are in
the US, consider PayPal + Venmo/Zelle as the primary options and keep UPI for
Indian clients. Adjust the currency labels and preset amounts to match.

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
The four guides are **demo content** written to show the format. Replace them with
your own trips — especially your family trips from California.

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
├── japan.html            Demo guide
├── portugal.html         Demo guide
├── kerala.html           Demo guide
├── bali.html             Demo guide
├── support.html          Pay what you wish
├── about.html            Story + FAQ
├── privacy.html          Plain-English privacy note
├── 404.html              Not found
├── favicon.svg
├── robots.txt
├── sitemap.xml
├── netlify.toml          Hosting headers
├── CONTENT.md            Template for your real trip details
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
