# Music Production Technology — Virginia State University

A static, no-build site for VSU's BA in Music, Concentration in Music
Production Technology: program overview, curriculum, certifications,
Trojan Soundworks (the student-run label), careers, faculty/advising
contacts, FAQ, and a working contact form. Content is sourced from the
MPT Student Welcome Packet.

## Structure

```
website/
├── index.html        # the whole site (single page, anchor-linked sections)
├── thank-you.html     # Netlify Forms success redirect
├── css/style.css
├── js/main.js         # mobile nav + hero waveform animation
├── images/trojan-soundworks-logo.png
└── netlify.toml
```

## Known placeholders / things to verify before launch

- **Apply/Request Info CTAs** currently point to the on-page contact
  form, not VSU's official undergraduate admissions/apply URL — swap in
  the real link once you have it.
- Course numbers, credit totals, and certification details marked
  `▸ VERIFY` in the welcome packet (e.g. semester 4 credit total, Studio
  Seminar course numbers, exact software versions, Dante exam fees)
  should be confirmed before this goes fully public.
- Colors now match VSU's official brand palette (pulled from the
  [Directors Institute site](https://vsu-directors-institute.netlify.app/)):
  true VSU orange is `#E87722` (used as-is for `--accent`). True VSU blue
  is `#0047BA`; `--accent-2` uses a lightened `#3b82f6` instead, since the
  true navy fails contrast as text/icon color on this site's dark
  background — swap back to `#0047BA` for any use against a light panel.
- Faculty contact info (offices, emails, phones) is reproduced from the
  welcome packet; update if anything has changed since it was written.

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
