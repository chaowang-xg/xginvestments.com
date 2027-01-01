# xginvestments.com

The public site of XG Investments LLC: one static page, no tracking, no outside requests.

- `docs/` is the built site. GitHub Pages serves it as is (`docs/CNAME` holds the domain).
- `build/` holds the sources: `build_site.py` (page markup and copy), `styles.css`, `main.js`, and the self-hosted title font (Instrument Serif, SIL Open Font License) and logo in `build/vendor/`.

## Changing the site

1. Edit the copy in `build/build_site.py`, the look in `build/styles.css`, or the portfolio map behavior in `build/main.js`.
2. Rebuild: `python3 build/build_site.py` (needs Python 3 with Pillow, and `rsvg-convert` for the icons).
3. Check: `python3 build/check_site.py` renders the page at 13 widths in light and dark and flags overflow, wrapped headline lines and console errors; `python3 build/check_interact.py` exercises the portfolio map. Both need Playwright with Chromium.
4. Bump `VERSION` in `build_site.py` when `styles.css` or `main.js` changes, so browsers fetch the new files.
5. Commit `build/` and `docs/` together.

The share image (`assets/og-image.png`) is rendered by `build/make_og.py`; rerun it only when the headline or the hero art changes.

## Notes

- The look is XG Design 2027. Colors, fonts, glass, the light behind the top, corners and motion are the generated block at the top of `build/styles.css`: change them in `design/xg-design/` of the xg-system repo, then run `python3 design/xg-design/export.py --website PATH` there, and `check.py --website PATH`. The shades of the pictures are the site's own.
- The glass bar takes over once the header has scrolled away. `main.js` slides the sage pill to the current section (`place`).
- Copy lives in one place: the HTML that `build_site.py` writes. `main.js` reads the portfolio text from the page's data attributes.
- The footer year needs no edit each January. The page is built with the build year (`YEAR` in `build_site.py`), and `main.js` moves it forward to the visitor's calendar year.
- The InnoBridge "Writing" block is in the page but hidden (`hidden` attribute); remove that attribute once the first research note is posted.
- Breakpoints follow the approved design boards: phone under 600px (iPhone Duo outer screen is 382px wide), 600px (Duo inner screen upright, 669px), 900px (Duo inner screen sideways, 951px), 1100px desktop.
- The dark theme follows the device setting.
- The portfolio caption box (desktop) and the detail line under each group (phone) hold a hidden copy of every text they can show, so their height is fixed and nothing moves when the text changes. `check_interact.py` reports `steady ... OK` for this.
- The hero headline sizes in `styles.css` are tuned to the width of the current three lines. If the headline changes, retune them and rerun `make_og.py`.
- `docs/_headers` sets security headers on hosts that read it (Cloudflare Pages, Netlify); GitHub Pages ignores it.
