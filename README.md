# Adwaitham — Brand & Product Showcase Website

Static promotional website and Microsoft Store privacy policy host for **Adwaitham**, built with zero frameworks, zero build steps, and zero external network requests.

## Pages

- `index.html` — Home (Brand hero, featured lineup, ethos)
- `products.html` — Products catalog (Flip Clock Desk and AudioDeck)
- `about.html` — About Adwaitham (story, engineering principles, local-first commitment)
- `flip-clock-desk.html` — Flip Clock Desk product page (hero app screenshot, 4 modes, 1080p screenshot gallery with lightbox, shortcuts)
- `audiodeck.html` — AudioDeck product page (real captured screenshots of Full Dock, Movie Mode, Conference Mode, Frost, Obsidian, Floating Bar & Tray Popup)
- `windline.html` — Windline Android offline intercom product page (16:9 hero showcase, 2 animated GIF demos, 8 portrait screenshots, specs)
- `privacy/` — Store-ready privacy policies:
  - `privacy/index.html`
  - `privacy/flip-clock-desk.html`
  - `privacy/audiodeck.html`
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
   - Flip Clock Desk Privacy Policy: `https://<your-domain>/privacy/flip-clock-desk.html`
   - AudioDeck Privacy Policy: `https://<your-domain>/privacy/audiodeck.html`
   - Update `sitemap.xml` with your final domain URL.
