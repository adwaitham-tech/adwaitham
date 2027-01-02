# Adwaitham — Brand & Product Showcase Website

Static promotional website and Microsoft Store privacy policy host for **Adwaitham**, built with zero frameworks, zero build steps, and zero external network requests.

## Pages

- `index.html` — Home (Brand hero, featured lineup, ethos)
- `products.html` — Products catalog (Timeline Clock, Auxline, and Windline)
- `about.html` — About Adwaitham (story, engineering principles, local-first commitment)
- `brand.html` — Brand Identity showcase (Preset B lockup, master brand mark sheet, technical construction blueprint, copyable color tokens, ratios, and SVG/PNG downloads)
- `assets/brand/` — Official Preset B brand assets (zero-dependency SVGs, favicons, app icon, OG card, 2400×1656 Brand Mark sheet, 2400×1656 Blueprint)
- `assets/products/` — Product assets organized into per-product subfolders (`timeline-clock/`, `auxline/`, `windline/` with `icons/`, `promo/`, `demos/`, `screenshots/`)
- `timeline-clock.html` — Timeline Clock product page (hero banner, 4 modes, 1080p screenshot gallery with lightbox, shortcuts)
- `auxline.html` — Auxline product page (real captured screenshots of Full Dock, Movie Mode, Conference Mode, Frost, Obsidian, Floating Bar & Tray Popup)
- `windline.html` — Windline Android offline intercom product page (16:9 hero showcase, 2 animated GIF demos, 8 portrait screenshots, specs)
- `privacy/` — Store-ready privacy policies:
  - `privacy/index.html`
  - `privacy/timeline-clock.html`
  - `privacy/auxline.html`
  - `privacy/windline.html`

## Local Preview

Open `index.html` directly in any browser, or run a local static server:

```powershell
python -m http.server 8080 --directory G:\Domain
```

## Deploy to GitHub Pages

1. Create a public GitHub repository (e.g., `adwaitham.github.io` or `adwaitham-site`).
2. Push all contents of `G:\Domain\` to the `main` branch.
3. In GitHub: **Settings → Pages → Build and deployment → Source: Deploy from a branch (`main` / `/root`)**.
4. *(Optional custom domain)* Add a `CNAME` file containing `adwaitham.com`, configure DNS records, and enable **Enforce HTTPS**.
5. Use these live URLs in Microsoft Partner Center:
   - Timeline Clock Privacy Policy: `https://<your-domain>/privacy/timeline-clock.html`
   - Auxline Privacy Policy: `https://<your-domain>/privacy/auxline.html`
   - Update `sitemap.xml` with your final domain URL.
