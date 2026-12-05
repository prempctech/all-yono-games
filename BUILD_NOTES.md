# Build notes — All Yono Games app + category pages

Built: 22 Nov 2026. Generator: `build_pages.py` (re-run it to regenerate everything
from `index.html` — it is the single source of truth).

## What was built

| Item | Count | Location |
|---|---|---|
| App pages | 55 | `apps/<slug>.html` |
| Category pages | 7 | `category/<cat>/index.html` |
| Shared stylesheet | 1 | `styles.css` (homepage CSS + inner-page additions) |
| Sitemap | 1 | `sitemap.xml` — 63 URLs (home + 55 apps + 7 categories) |

URL structure (all on `https://allyonogameshub.online`):

- App page: `/apps/<slug>.html` — e.g. `/apps/yonovip.html`
- Category page: `/category/<cat>/` — e.g. `/category/rummy/`

## Data source — nothing invented

Every app fact (name, category, bonus text, min. withdrawal, referral link) was
copied programmatically from that app's card in `index.html`. All 55 referral
links were verified byte-for-byte against the homepage cards after generation.

- Min. withdrawal is ₹100 on every card, so ₹100 on every app page.
- Bonus "last checked" date on every page: **22 Nov 2026** (homepage build / audit date).
- 21 apps have a specific bonus on their card (amounts, login bonus, cashback).
  The other **34 apps only say "Sign-up bonus credited in the app after
  registration"** — their titles/metas say "Sign-Up Bonus & ₹100 Min Withdrawal"
  instead of an invented amount.

## Category split (by each card's displayed category)

- Rummy 22 · Slots 8 · Spin 8 · Yono 3 · Jaiho 3 · Bingo 1 · Arcade 10 = 55
- Apps with several tags (e.g. Jaiho777 tagged "jaiho arcade") are listed under
  their primary displayed category only.
- The homepage "Bingo & Arcade" filter chip is split into separate Bingo and
  Arcade category pages, per the SEO report's 7-category structure.

## Page contents (app pages)

Unique title + meta description, self-canonical, og tags + og:image
(`/og-image.png`), Twitter large card, one H1, overview table (bonus, min.
withdrawal, category, platform), Download button (exact referral link) +
copy-link button, breadcrumbs (Home > Category > App), how-to-download (5 steps),
bonus-claim + withdrawal sections, a short Hindi section, 3 FAQs, 4 related apps,
18+ disclaimer + SBI non-affiliation line. JSON-LD: BreadcrumbList +
SoftwareApplication + FAQPage.

Category pages: own title/meta/canonical, H1, intro with real counts and app
names, the category's app cards (name links to its app page + Download button),
about-category guidance, disclaimer. JSON-LD: BreadcrumbList + ItemList.

## Design / size decisions

- Pages reuse the homepage's look via shared `styles.css` (homepage CSS extracted
  verbatim + a small inner-page section). No per-page inline CSS bloat.
- **No embedded base64 logos.** 49 of 55 apps only have a base64 logo on the
  homepage; app/category pages use a lightweight initial tile instead (the 6
  apps that already use a gradient initial tile on the homepage keep their exact
  gradient). Largest app page is ~24 KB; largest category page ~65 KB.
- Header brand mark is a text spade glyph (♠) instead of the homepage's base64
  logo image, for the same reason.
- APK size, games-inside-the-app and ratings are **not** on any app page — the
  homepage cards don't carry that data and the report says to include it only
  "if you know it".

## NOT done (out of scope for this task — needs a decision)

1. **Homepage not edited (per instructions).** Homepage cards do NOT yet link to
   the new app pages, and the homepage does not link to the category pages.
   Internal linking is currently one-way (app/category pages link up to home).
   For the full SEO benefit, the next step is to link each homepage card name to
   its `/apps/<slug>.html` page and add category links — that edit is left for
   review.
2. **Guides not built.** The report also recommends 5 guide pages
   (`/guide/yono-apk-download/` etc.), `/best-yono-games/` and `/new-yono-apps/`.
   Not built — task scoped app + category pages only.
3. **`robots.txt` NOT edited (per instructions).** Its `Sitemap:` line still
   points to `https://yonogameshub.netlify.app/sitemap.xml`, while the new
   `sitemap.xml` lists `allyonogameshub.online` URLs. Update the robots.txt
   Sitemap line to `https://allyonogameshub.online/sitemap.xml` when pushing.
4. No GitHub push, no Netlify changes, no GSC/GA4 — local files only, as asked.

## Full URL list

### App pages (55)

- https://allyonogameshub.online/apps/yonorummy.html
- https://allyonogameshub.online/apps/spincrush.html
- https://allyonogameshub.online/apps/maxrummy.html
- https://allyonogameshub.online/apps/yonogames.html
- https://allyonogameshub.online/apps/spingold.html
- https://allyonogameshub.online/apps/jaihoslots.html
- https://allyonogameshub.online/apps/slots567.html
- https://allyonogameshub.online/apps/jackpots789.html
- https://allyonogameshub.online/apps/bet213.html
- https://allyonogameshub.online/apps/toprummy.html
- https://allyonogameshub.online/apps/indclub.html
- https://allyonogameshub.online/apps/jaiho777.html
- https://allyonogameshub.online/apps/mbmbet.html
- https://allyonogameshub.online/apps/gogorummy.html
- https://allyonogameshub.online/apps/spinwinner.html
- https://allyonogameshub.online/apps/spinlucky.html
- https://allyonogameshub.online/apps/slotswinner.html
- https://allyonogameshub.online/apps/indslots.html
- https://allyonogameshub.online/apps/rummy365.html
- https://allyonogameshub.online/apps/yonoslots.html
- https://allyonogameshub.online/apps/yonoarcade.html
- https://allyonogameshub.online/apps/jaihospin.html
- https://allyonogameshub.online/apps/jaihoarcade.html
- https://allyonogameshub.online/apps/netavip.html
- https://allyonogameshub.online/apps/rummy91.html
- https://allyonogameshub.online/apps/yn777.html
- https://allyonogameshub.online/apps/jaihowin.html
- https://allyonogameshub.online/apps/shareslots.html
- https://allyonogameshub.online/apps/spin101.html
- https://allyonogameshub.online/apps/yonovip.html
- https://allyonogameshub.online/apps/spin777.html
- https://allyonogameshub.online/apps/bingo101.html
- https://allyonogameshub.online/apps/yono777.html
- https://allyonogameshub.online/apps/jaihorummy.html
- https://allyonogameshub.online/apps/indrummy.html
- https://allyonogameshub.online/apps/rummy888.html
- https://allyonogameshub.online/apps/cashrummy.html
- https://allyonogameshub.online/apps/mahagames.html
- https://allyonogameshub.online/apps/rummy123.html
- https://allyonogameshub.online/apps/rummyzip.html
- https://allyonogameshub.online/apps/goldrummy.html
- https://allyonogameshub.online/apps/jeetspin.html
- https://allyonogameshub.online/apps/jaihoplay.html
- https://allyonogameshub.online/apps/inrrummy.html
- https://allyonogameshub.online/apps/winrummy.html
- https://allyonogameshub.online/apps/rummyludo.html
- https://allyonogameshub.online/apps/bossrummy.html
- https://allyonogameshub.online/apps/moneyrummy.html
- https://allyonogameshub.online/apps/viprummy.html
- https://allyonogameshub.online/apps/rumblerummy.html
- https://allyonogameshub.online/apps/clubinr.html
- https://allyonogameshub.online/apps/spinrummy.html
- https://allyonogameshub.online/apps/slotsspin.html
- https://allyonogameshub.online/apps/loverummy.html
- https://allyonogameshub.online/apps/z101.html

### Category pages (7)

- https://allyonogameshub.online/category/rummy/ (22 apps)
- https://allyonogameshub.online/category/slots/ (8 apps)
- https://allyonogameshub.online/category/spin/ (8 apps)
- https://allyonogameshub.online/category/yono/ (3 apps)
- https://allyonogameshub.online/category/jaiho/ (3 apps)
- https://allyonogameshub.online/category/bingo/ (1 app)
- https://allyonogameshub.online/category/arcade/ (10 apps)

## 5 Dec 2026 — Promo codes page rebuilt (reference-style)
- promo-codes/index.html rebuilt by build_promo_codes.py to match
  https://today.promocode.workers.dev: grouped by app, search box, code
  pills with copy buttons, voucher sub-sections, purple download button
  per card, dark cards. 89 apps, 182 codes, 5 vouchers (5 Dec 2026).
- Codes fetched from the public JSON feed behind that page
  (https://tspuben.shop/allcodes). Their app_link values are someone
  else's referral links and are NEVER used — download buttons use OUR
  referral links from ../telegram-promo-monitor/app-links.json (55 of 89
  apps), else our own app page, else no button. Their logos are NOT
  hotlinked — local logos/ used when present (54 of 89), else an
  initial-letter tile.
- build_pages.py no longer writes promo-codes/index.html (see its header).
  Rebuild the page with: python3 build_promo_codes.py
  NOTE: codes go stale daily — re-run the builder to refresh them.
- app-links.json: 567Slots referral fixed 5 Dec 2026 to the current link
  https://join567slots.cc/?code=3HVB281J7Y2&t=1796485103 (was the stale
  join567slots1.com domain; same code). Fixes the website button and
  future Telegram reposts.
