# NIKARA Advisory: how to update the website

The site is static HTML hosted on GitHub Pages (domain in `CNAME`). Pages are generated from this folder.

## Changing text
- English: `content_en.py` (primary version)
- Serbian: `content_sr.py` (same structure; keep both in sync)
- Articles and case studies: `articles.py`

Then rebuild from the repository root:

```
NIKARA_CONTACT_EMAIL=info@nikaraadvisory.com NIKARA_FOUNDER_EMAIL=sara@nikaraadvisory.com python3 _build/build.py
```

The generator writes the English pages to the root, the Serbian pages to `/sr/`, plus `sitemap.xml`, `robots.txt`, `404.html` and `assets/js/config.js`.

## Settings (`SITE` at the top of `build.py`)
| Key | Purpose |
|---|---|
| `NIKARA_CONTACT_EMAIL` (environment variable) | Public contact email; also where forms send inquiries |
| `linkedin` | Sara's LinkedIn URL. While empty, "Connect with Sara" leads to the contact form |
| `photos` | File names in `assets/img/` for `hero` (vertical portrait, min. 1200×1600), `founder` and `speaking`. Empty = labelled placeholder |
| `form_endpoint` | Optional form service (e.g. Formspree). While empty, forms open a pre-filled email |

## Analytics
None is installed. Every CTA has a `data-track` attribute. Once an analytics tool is approved and added, `assets/js/site.js` forwards those clicks to `window.dataLayer`. Update the privacy policy at the same time.

## Design
- Styles: `assets/css/site.css`
- Behaviour: `assets/js/site.js`
- Fonts are self-hosted in `assets/fonts/` (no Google Fonts requests)
