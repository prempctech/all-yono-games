#!/usr/bin/env python3
"""Build the reference-style promo-codes page for All Yono Games.

Rebuilds promo-codes/index.html like https://today.promocode.workers.dev:
grouped by app, search box, code pills with copy buttons, voucher
sub-sections, purple download button per card, dark cards.

DATA (user order, 5 Dec 2026): the code list is fetched from the public
JSON feed behind that page (https://tspuben.shop/allcodes). The CODES
are public promo codes from the source Telegram channel — safe to reuse.
Their app_link values are SOMEONE ELSE'S referral links and are NEVER
used: the download button uses OUR referral link from
~/workspace/telegram-promo-monitor/app-links.json when we have one,
else our own app page, else no button. Their logos are NOT hotlinked:
our local logos/ are used when we have one, else an initial tile.

Run: python3 build_promo_codes.py   (from workspace/deploy-allyonogames/)
Outputs: promo-codes/index.html only. Does NOT push/deploy.
NOTE: build_pages.py also generates promo-codes/index.html (from the
monitor log) — do NOT run it after this without re-running this script,
or the reference-style page gets overwritten by the old flat list.
"""
import html as H
import json
import os
import re
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://allyonogameshub.online"
FEED = "https://tspuben.shop/allcodes"
APP_LINKS = os.path.normpath(os.path.join(ROOT, "..", "telegram-promo-monitor",
                                          "app-links.json"))
TODAY = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%d %b %Y")


def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def fetch_feed():
    req = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read().decode("utf-8"))
    assert isinstance(data, list) and data, "feed did not return a non-empty list"
    return data


def load_ours():
    ours = {}
    with open(APP_LINKS, encoding="utf-8") as f:
        for a in json.load(f):
            for key in (a.get("slug"), a.get("name")):
                if key:
                    ours.setdefault(norm(key), a)
    return ours


def local_logo(slug):
    for ext in ("png", "jpg", "jpeg", "webp"):
        p = os.path.join(ROOT, "logos", f"{slug}.{ext}")
        if os.path.exists(p):
            return f"/logos/{slug}.{ext}"
    return None


def main():
    feed = fetch_feed()
    ours = load_ours()
    print(f"feed apps: {len(feed)}; our referral apps: {len(set(id(v) for v in ours.values()))}")

    cards = []
    total_codes = 0
    total_vouchers = 0
    with_link = 0
    with_logo = 0
    for app in feed:
        name = app.get("app_name", "").strip()
        codes = [str(c) for c in app.get("promo_codes") or []]
        vouchers = [str(c) for c in app.get("game_voucher_codes") or []]
        total_codes += len(codes)
        total_vouchers += len(vouchers)
        key = norm(name) or norm(app.get("app_id"))
        o = ours.get(key) or ours.get(norm(app.get("app_id")))
        slug = (o or {}).get("slug")
        referral = (o or {}).get("referral_link")
        app_page = None
        if slug and os.path.exists(os.path.join(ROOT, "apps", f"{slug}.html")):
            app_page = f"/apps/{slug}.html"
        logo = local_logo(slug) if slug else None
        if logo:
            with_logo += 1
        dl = referral or app_page
        if referral:
            with_link += 1
        cards.append({
            "name": name, "codes": codes, "vouchers": vouchers,
            "slug": slug, "referral": referral, "app_page": app_page,
            "logo": logo, "dl": dl,
        })
    print(f"cards: {len(cards)}; total codes: {total_codes}; vouchers: {total_vouchers}; "
          f"with OUR download link: {with_link}; with local logo: {with_logo}")

    # ---- build card HTML ----
    parts = []
    for c in cards:
        n = len(c["codes"])
        m = len(c["vouchers"])
        count = f"{n} Promo Codes" + (f" &bull; {m} Vouchers" if m else "")
        if c["logo"]:
            logo_html = (f'<img class="code-logo" src="{H.escape(c["logo"])}" '
                         f'alt="{H.escape(c["name"])} logo" loading="lazy" '
                         f'width="48" height="48">')
        else:
            initial = (c["name"][:1] or "?").upper()
            logo_html = f'<span class="code-logo code-logo-fallback" aria-hidden="true">{H.escape(initial)}</span>'
        if c["app_page"]:
            name_html = f'<a href="{H.escape(c["app_page"])}">{H.escape(c["name"])}</a>'
        else:
            name_html = H.escape(c["name"])
        if c["dl"]:
            dl_html = (
                f'<a class="code-dl" href="{H.escape(c["dl"])}" target="_blank" '
                f'rel="noopener" data-app-slug="{H.escape(c["slug"] or "")}" '
                f'data-app-name="{H.escape(c["name"])}" '
                f'aria-label="Download {H.escape(c["name"])}">'
                f'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" '
                f'stroke="currentColor" stroke-width="2.4" stroke-linecap="round" '
                f'stroke-linejoin="round" aria-hidden="true">'
                f'<path d="M12 3v12"/><path d="m6 11 6 6 6-6"/><path d="M4 21h16"/></svg></a>')
        else:
            dl_html = ""
        pills = "".join(
            f'<div class="code-pill"><code>{H.escape(code)}</code>'
            f'<button class="copy-pill" type="button" data-copy="{H.escape(code, quote=True)}" '
            f'aria-label="Copy code {H.escape(code, quote=True)}">'
            f'<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'<rect x="9" y="9" width="13" height="13" rx="2"/>'
            f'<path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>'
            f'</button></div>'
            for code in c["codes"])
        voucher_html = ""
        if c["vouchers"]:
            vpills = "".join(
                f'<div class="code-pill"><code>{H.escape(v)}</code>'
                f'<button class="copy-pill" type="button" data-copy="{H.escape(v, quote=True)}" '
                f'aria-label="Copy voucher {H.escape(v, quote=True)}">'
                f'<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" '
                f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
                f'<rect x="9" y="9" width="13" height="13" rx="2"/>'
                f'<path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>'
                f'</button></div>'
                for v in c["vouchers"])
            voucher_html = (f'<div class="code-vouchers">'
                            f'<p class="voucher-label">&#127915; Voucher</p>{vpills}</div>')
        parts.append(
            f'<article class="code-card" data-app="{H.escape(norm(c["name"]), quote=True)}">\n'
            f'  <div class="code-card-head">{logo_html}\n'
            f'    <div class="code-app"><h3>{name_html}</h3>\n'
            f'    <p class="code-count">{count}</p></div>{dl_html}\n  </div>\n'
            + (f'  <div class="code-pills">{pills}</div>\n' if pills else "")
            + (f'  {voucher_html}\n' if voucher_html else "")
            + '</article>')
    cards_html = "\n".join(parts)

    css = """
<style>
.codes-dark{background:#0b1220;border:1px solid #1e293b;border-radius:16px;padding:20px 18px 24px;margin-top:18px}
.codes-dark .codes-banner{background:#111827;border:1px solid #1f2937;border-radius:12px;text-align:center;padding:14px 10px;margin:14px 0;font-size:1.25rem;font-weight:800;color:#f8fafc}
.codes-dark .codes-banner em{font-style:normal;color:#fbbf24}
.codes-search{width:100%;box-sizing:border-box;background:#0f172a;border:1px solid #334155;border-radius:10px;color:#f1f5f9;padding:12px 14px 12px 40px;font-size:1rem;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2394a3b8' stroke-width='2' stroke-linecap='round'%3E%3Ccircle cx='11' cy='11' r='7'/%3E%3Cpath d='m20 20-3.5-3.5'/%3E%3C/svg%3E");background-repeat:no-repeat;background-position:12px center;background-size:18px}
.codes-search::placeholder{color:#64748b}
.codes-search:focus{outline:2px solid #7c3aed;border-color:#7c3aed}
.codes-grid{display:grid;gap:14px;margin-top:16px}
.code-card{background:#111c33;border:1px solid #22304d;border-radius:14px;padding:16px}
.code-card-head{display:flex;align-items:center;gap:12px}
.code-logo{width:48px;height:48px;border-radius:10px;object-fit:cover;flex:none;background:#1e293b}
.code-logo-fallback{display:flex;align-items:center;justify-content:center;font-size:1.5rem;font-weight:800;color:#fff;background:linear-gradient(135deg,#7c3aed,#2563eb)}
.code-app{min-width:0;flex:1}
.code-app h3{margin:0;font-size:1.1rem;color:#fff}
.code-app h3 a{color:#fff;text-decoration:none}
.code-app h3 a:hover{text-decoration:underline}
.code-count{margin:2px 0 0;color:#94a3b8;font-size:.88rem;font-weight:600}
.code-dl{flex:none;width:44px;height:44px;border-radius:10px;display:flex;align-items:center;justify-content:center;background:#7c3aed;color:#fff;text-decoration:none}
.code-dl:hover{background:#6d28d9}
.code-pills{display:grid;gap:8px;margin-top:14px}
.code-pill{display:flex;align-items:center;gap:8px;background:#0b1220;border:1px solid #1e293b;border-radius:10px;padding:10px 12px}
.code-pill code{flex:1;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-weight:700;color:#f1f5f9;word-break:break-all;font-size:.95rem}
.copy-pill{flex:none;width:34px;height:34px;border-radius:8px;border:0;background:#0d9488;color:#fff;display:flex;align-items:center;justify-content:center;cursor:pointer}
.copy-pill:hover{background:#0f766e}
.copy-pill.copied{background:#16a34a}
.code-vouchers{margin-top:14px}
.voucher-label{margin:0 0 8px;color:#fbbf24;font-weight:800;font-size:.9rem}
.codes-none{display:none;color:#94a3b8;text-align:center;padding:18px 0 6px;font-weight:600}
@media (min-width:760px){.codes-grid{grid-template-columns:1fr 1fr}}
</style>
"""

    js = """
<script>
(function(){
  var box=document.getElementById('codesSearch');
  var cards=Array.prototype.slice.call(document.querySelectorAll('.code-card'));
  var none=document.getElementById('codesNone');
  if(box){
    box.addEventListener('input',function(){
      var q=box.value.trim().toLowerCase();
      var shown=0;
      cards.forEach(function(c){
        var hit=!q||c.getAttribute('data-app').indexOf(q.replace(/[^a-z0-9]/g,''))>=0
          ||c.textContent.toLowerCase().indexOf(q)>=0;
        c.style.display=hit?'':'none';
        if(hit) shown++;
      });
      if(none) none.style.display=shown?'none':'block';
    });
  }
  var toast=document.getElementById('toast'),toastText=document.getElementById('toastText'),t=null;
  function showToast(m){ if(!toast) return; toastText.textContent=m; toast.classList.add('show'); clearTimeout(t); t=setTimeout(function(){toast.classList.remove('show');},2000); }
  document.querySelectorAll('.copy-pill').forEach(function(b){
    b.addEventListener('click',function(){
      var code=b.getAttribute('data-copy');
      function done(){ b.classList.add('copied'); b.innerHTML='&#10003;'; setTimeout(function(){ b.classList.remove('copied'); b.innerHTML='<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>'; },1600); showToast('Code copied'); }
      function fallback(){ var ta=document.createElement('textarea'); ta.value=code; document.body.appendChild(ta); ta.select(); try{document.execCommand('copy'); done();}catch(e){} document.body.removeChild(ta); }
      if(navigator.clipboard&&navigator.clipboard.writeText){ navigator.clipboard.writeText(code).then(done,function(){fallback();}); }
      else fallback();
    });
  });
})();
</script>
"""

    # ---- splice into the current page shell ----
    path = os.path.join(ROOT, "promo-codes", "index.html")
    cur = open(path, encoding="utf-8").read()
    head, rest = cur.split("</head>", 1)
    head = re.sub(r"<title>.*?</title>",
                  "<title>Yono Promo Codes \u2013 Today\u2019s Latest Promo Codes | All Yono Games</title>",
                  head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  f'<meta name="description" content="Today\u2019s latest Yono promo codes by app. Search your app, copy the code and paste it inside the app to claim the bonus. Updated {TODAY}.">',
                  head, count=1)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*(">)',
                  lambda m: m.group(1) + "Yono Promo Codes – Today’s Latest Promo Codes | All Yono Games" + m.group(2),
                  head, count=1)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*(">)',
                  lambda m: m.group(1) + f"Today’s latest Yono promo codes by app. Search your app, copy the code and paste it inside the app. Updated {TODAY}." + m.group(2),
                  head, count=1)
    head = re.sub(r'(<meta name="twitter:title" content=")[^"]*(">)',
                  lambda m: m.group(1) + "Yono Promo Codes – Today’s Latest Promo Codes | All Yono Games" + m.group(2),
                  head, count=1)
    head = re.sub(r'(<meta name="twitter:description" content=")[^"]*(">)',
                  lambda m: m.group(1) + f"Today’s latest Yono promo codes by app. Search your app, copy the code and paste it inside the app. Updated {TODAY}." + m.group(2),
                  head, count=1)
    head = head + css + "</head>"

    main_start = rest.index("<main")
    main_end = rest.index("</main>")
    main_open_end = rest.index(">", main_start) + 1
    main_inner = rest[main_open_end:main_end]
    # Keep the How-to + Disclaimer sections verbatim; replace hero + list.
    howto = main_inner[main_inner.index('    <h2>How to use a promo code</h2>'):]
    hero = f"""  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span class="sep">\u203a</span><span>Promo Codes</span></nav>

  <section class="app-hero">
    <div>
      <h1>&#127873; Yono Promo Codes</h1>
      <p class="lede">All promo codes from today&rsquo;s daily video &mdash; search your app, copy the code and paste it inside the app to claim the bonus. Codes expire, so use today&rsquo;s codes today.</p>
      <p class="checked-line">Updated {TODAY} &middot; {len(cards)} apps &middot; {total_codes} codes &middot; 18+ only</p>
      <div class="app-cta">
        <a class="btn btn-tg" href="https://t.me/pcearningwala" target="_blank" rel="noopener">Join Telegram for new codes</a>
      </div>
    </div>
  </section>

  <section class="codes-dark">
    <div class="codes-banner">Today&rsquo;s Latest <em>Promo Code</em></div>
    <input id="codesSearch" class="codes-search" type="search" placeholder="Search App..." aria-label="Search app">
    <div class="codes-grid">
{cards_html}
    </div>
    <p class="codes-none" id="codesNone">No app matches that search.</p>
    <p class="mini-note" style="color:#94a3b8">Codes are listed exactly as published today. A code works only in the app it is listed under, and some codes expire quickly &mdash; if a code does not work, it has likely expired. For the newest codes the moment they drop, join <a href="https://t.me/pcearningwala" target="_blank" rel="noopener" style="color:#c4b5fd"> @pcearningwala</a>.</p>
  </section>

"""
    new_main = rest[:main_open_end] + "\n" + hero + howto + rest[main_end:]
    new = head + new_main
    new = new.replace("</body>", js + "</body>", 1)
    open(path, "w", encoding="utf-8").write(new)
    print(f"wrote {path} ({len(new)} bytes)")


if __name__ == "__main__":
    main()
