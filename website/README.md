# Music Production Technology — Program Website

A static, no-build marketing/admissions site for a Music Production
Technology program: hero, program overview, curriculum, studio/gear,
faculty, outcomes, admissions/pricing, FAQ, and a working contact form.

## Structure

```
website/
├── index.html        # the whole site (single page, anchor-linked sections)
├── thank-you.html     # Netlify Forms success redirect
├── css/style.css
├── js/main.js         # mobile nav + hero waveform animation
└── netlify.toml
```

## Customize before launch

Everything is placeholder content — search `index.html` for these and
replace with real info:

- Program name, tagline, and stats in the `.hero` section
- Curriculum terms/weeks under `#curriculum`
- Faculty names/bios under `#faculty`
- Testimonials and outcome stats under `#outcomes`
- Tuition figure and schedule under `#admissions` / `.pricing-card`
- Email, phone, and address under `#contact` (`.contact-details`)
- Colors/fonts: CSS variables at the top of `css/style.css` (`--accent`,
  `--accent-2`, `--font-display`, `--font-body`)

## Contact form (Netlify Forms)

The form in `#contact` uses `data-netlify="true"`, which Netlify detects
automatically at deploy time — no backend or serverless function needed.
Submissions land in **Site settings → Forms** in the Netlify dashboard,
where you can also configure email notifications or a Zapier/Slack
integration. `netlify-honeypot="bot-field"` is spam protection; leave the
hidden field in place.

## Deploy to Netlify

**Option A — drag and drop**
1. Zip or select the `website/` folder contents.
2. On [app.netlify.com](https://app.netlify.com), go to **Sites** →
   drag the folder onto the deploy area.

**Option B — connect this Git repo (recommended, gets auto-deploys on push)**
1. In Netlify: **Add new site → Import an existing project** → connect
   this GitHub repo.
2. Set **Base directory** to `website`.
3. Build command: leave blank. Publish directory: `.` (relative to the
   base directory — Netlify will resolve it to `website/`).
4. Deploy. Netlify will pick up `website/netlify.toml` automatically and
   detect the contact form on the next build.

**Option C — Netlify CLI**
```bash
npm install -g netlify-cli
cd website
netlify deploy --prod
```

## Local preview

No build step — just open `index.html` in a browser, or serve it:

```bash
cd website
python3 -m http.server 8000
# visit http://localhost:8000
```

(The contact form won't actually submit until it's deployed on Netlify —
`data-netlify` only works on Netlify's servers.)
