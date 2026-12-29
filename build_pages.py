#!/usr/bin/env python3
"""Build app pages + category pages for All Yono Games (allyonogameshub.online).

Source of truth: index.html (homepage, 66 apps). Never invents bonuses, links
or referral codes — every app fact is copied from its homepage card.
Run: python3 build_pages.py   (from workspace/deploy-allyonogames/)
Outputs: apps/<slug>.html (66), category/<cat>/index.html (7),
promo-codes/index.html is built by build_promo_codes.py (reference-style
app cards, codes fetched from the public feed behind
today.promocode.workers.dev) — build_pages.py does NOT write it anymore
(5 Dec 2026), so a rebuild here cannot overwrite the new page.
Does NOT touch index.html, robots.txt, og-image.png. Does NOT push/deploy.
Promo codes shown are taken ONLY from ~/workspace/telegram-promo-monitor/
monitor.log (most recent ~15 distinct codes) — never invented; the user's
own referral codes are excluded (a referral code is not a promo code).
"""
import json
import os
import re
import html as H
from hashlib import md5

ROOT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://allyonogameshub.online"
CHECKED = "22 Nov 2026"
TG = "https://t.me/pcearningwala"

src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()

# ---------------------------------------------------------------- parse cards
cards = re.findall(
    r'<article class="card[^>]*data-slug="([^"]+)"[^>]*data-name="([^"]+)"'
    r'[^>]*data-tags="([^"]*)"[^>]*>(.*?)</article>', src, re.S)
assert len(cards) == 66, f"expected 66 cards, got {len(cards)}"

apps = []
for slug, name_attr, tags, body in cards:
    h3 = re.search(r'<h3>(.*?)</h3>', body, re.S).group(1)
    cat = re.search(r'<span class="cat">([^<]+)</span>', h3).group(1)
    clean = re.sub(r'<span class="cat">.*?</span>', '', h3)
    clean = re.sub(r'<span class="hot">.*?</span>', '', clean)
    name = H.unescape(re.sub(r'<[^>]+>', '', clean)).strip()
    bonus_html = re.search(r'<p class="bonus">.*?<span>(.*?)</span>', body, re.S).group(1)
    bonus_plain = H.unescape(re.sub(r'<[^>]+>', '', bonus_html)).strip()
    bonus_plain = re.sub(r'\s+', ' ', bonus_plain)
    wd = re.search(r'Min\. Withdraw <b>([^<]+)</b>', body).group(1)
    link = H.unescape(re.search(r'<a class="btn btn-dl" href="([^"]+)"', body).group(1))
    mono = re.search(r'<span class="mono" style="([^"]*)"[^>]*>([^<]*)</span>', body)
    apps.append({
        "slug": slug, "name": name, "cat": cat, "tags": tags,
        "bonus": bonus_plain, "min_wd": wd, "link": link,
        "checked": "29 Dec 2026" if slug.startswith("diwa") else CHECKED,
        "mono_text": mono.group(2) if mono else None,
        "mono_style": mono.group(1) if mono else None,
    })

CATS = ["Rummy", "Slots", "Spin", "Yono", "Jaiho", "Bingo", "Arcade"]
CAT_SLUG = {c: c.lower() for c in CATS}
by_cat = {c: [a for a in apps if a["cat"] == c] for c in CATS}
assert sum(len(v) for v in by_cat.values()) == 66, "category split != 66"
assert all(len(v) > 0 for v in by_cat.values()), "empty category!"

# ---------------------------------------------------------------- helpers
def esc(s):
    return H.escape(str(s), quote=True)

def trunc_words(s, n):
    s = re.sub(r'\s+', ' ', s).strip()
    if len(s) <= n:
        return s
    return s[:n].rsplit(' ', 1)[0]

GRADS = [
    "background:linear-gradient(140deg,hsl(183 72% 46%),hsl(223 78% 32%))",
    "background:linear-gradient(140deg,hsl(348 82% 52%),hsl(280 70% 38%))",
    "background:linear-gradient(140deg,hsl(45 90% 48%),hsl(20 85% 45%))",
    "background:linear-gradient(140deg,hsl(150 65% 38%),hsl(190 70% 32%))",
    "background:linear-gradient(140deg,hsl(265 70% 55%),hsl(210 75% 40%))",
    "background:linear-gradient(140deg,hsl(0 0% 32%),hsl(220 60% 30%))",
]

def initials(name):
    words = re.findall(r'[A-Za-z0-9]+', name)
    if len(words) >= 2:
        return (words[0][0] + words[1][0]).upper()
    return name[:2].upper()

def tile(a, big=False):
    """Initial tile (no embedded logo images — pages stay lightweight)."""
    text = a["mono_text"] or initials(a["name"])
    if a["mono_style"]:
        style = a["mono_style"]
    else:
        style = GRADS[int(md5(a["slug"].encode()).hexdigest(), 16) % len(GRADS)]
    cls = "logo logo-lg" if big else "logo"
    return (f'<div class="{cls}"><span class="mono" style="{esc(style)}" '
            f'aria-hidden="true">{esc(text)}</span></div>')

def short_bonus(bonus):
    """First clause of the bonus text, without the 'Sign-up bonus:' prefix."""
    s = bonus
    s = re.sub(r'^Sign-up bonus:\s*', '', s)
    s = s.split('·')[0].strip()
    return trunc_words(s, 42)

def bonus_sentence(bonus):
    return bonus if bonus.endswith('.') else bonus + '.'

GIFT_SVG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="8" '
            'width="18" height="4"/><path d="M12 8v13M5 12v9h14v-9M12 8s-4.5.2-4.5-2.3C7.5 3.6 10 3.4 '
            '11 4.6 11.8 5.6 12 8 12 8Zm0 0s4.5.2 4.5-2.3C16.5 3.6 14 3.4 13 4.6 12.2 5.6 12 8 12 8Z"/></svg>')
WALLET_SVG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
              'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 7H5a2 2 0 0 1 '
              '0-4h13v4"/><path d="M3 5v13a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-8a1 1 0 0 0-1-1H5a2 2 0 '
              '0 1-2-2Z"/><circle cx="16.5" cy="14.5" r="1" fill="currentColor"/></svg>')
DL_SVG = ('<svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" '
          'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
          '<path d="M12 3v12m0 0 4.5-4.5M12 15 7.5 10.5M4 20h16"/></svg>')
COPY_SVG = ('<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
            'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            '<rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 '
            '0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>')
TG_SVG = ('<svg viewBox="0 0 24 24" width="19" height="19" fill="currentColor" aria-hidden="true">'
          '<path d="M21.9 4.6c.2-1-.6-1.7-1.5-1.3L2.7 10c-.9.4-.9 1.6.1 1.9l4.4 1.4 1.7 5.4c.3.8 '
          '1.3 1 1.9.4l2.4-2.3 4.6 3.4c.7.5 1.8.1 2-.8l2.1-14.8ZM8.4 12.7l9.2-5.8c.2-.1.4.2.2.3l-7.7 '
          '7-.3 3-1.4-4.5Z"/></svg>')
SHARE_SVG = ('<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
              'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
              '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/>'
              '<path d="m8.6 13.5 6.8 4M15.4 6.5l-6.8 4"/></svg>')

def share_btn(url, title, label="Share"):
    """Native Web Share button (navigator.share, falls back to Copy link).
    Shares the app page URL so shared links bring visitors to the site."""
    return (f'<button class="btn btn-share" type="button" data-share="{esc(url)}" '
            f'data-share-title="{esc(title)}" aria-label="Share this page">{SHARE_SVG}{label}</button>')

CAT_NAV = "".join(
    f'<a href="/category/{CAT_SLUG[c]}/">{c}</a>' for c in CATS)

def header():
    return f'''<header class="site">
  <div class="wrap header-in">
    <a class="brand" href="/" aria-label="All Yono Games – home">
      <span class="brand-mark" aria-hidden="true"><span class="brand-spade">&#9824;</span></span>
      <span><span class="brand-name">All <em>Yono</em> Games</span><span class="brand-sub">55 Apps &middot; One Download Hub</span></span>
    </a>
    <nav class="main" aria-label="Main">
      <a href="/">Apps</a>
      <a href="/promo-codes/">Promo Codes</a>
      {CAT_NAV}
      <a class="btn btn-tg header-tg keep" href="{TG}" target="_blank" rel="noopener">{TG_SVG}<span>Join Telegram</span></a>
    </nav>
  </div>
</header>'''

def footer():
    links = "".join(f'<a href="/category/{CAT_SLUG[c]}/">{c}</a>' for c in CATS)
    return f'''<footer class="site">
  <div class="wrap footer-in">
    <div>
      <div class="brand-name" style="margin-bottom:8px">All <em>Yono</em> Games</div>
      <p>All 55 Yono, Rummy, Slots, Spin, Jaiho and Bingo apps in one place. This is a directory of third-party apps &mdash; play responsibly, 18+ only.</p>
    </div>
    <div class="footer-links">
      <a href="/">All Apps</a>
      <a href="/promo-codes/">Promo Codes</a>
      {links}
      <a href="{TG}" target="_blank" rel="noopener">Telegram Channel</a>
    </div>
  </div>
</footer>'''

COPY_JS = '''<div class="toast" id="toast" role="status" aria-live="polite"><span id="toastText"></span></div>
<script>
(function(){
  var toast=document.getElementById('toast'),toastText=document.getElementById('toastText'),t=null;
  function showToast(m){ if(!toast) return; toastText.textContent=m; toast.classList.add('show'); clearTimeout(t); t=setTimeout(function(){toast.classList.remove('show');},2400); }
  document.querySelectorAll('[data-copy]').forEach(function(b){
    b.addEventListener('click',function(){
      var link=b.getAttribute('data-copy'), label=b.getAttribute('data-label')||'Copy link';
      function done(){ b.innerHTML='Copied &#10003;'; setTimeout(function(){ b.innerHTML=label; },2000); showToast('Link copied'); }
      function fallback(){ var ta=document.createElement('textarea'); ta.value=link; document.body.appendChild(ta); ta.select(); try{document.execCommand('copy'); done();}catch(e){} document.body.removeChild(ta); }
      if(navigator.clipboard&&navigator.clipboard.writeText){ navigator.clipboard.writeText(link).then(done,function(){fallback();}); }
      else fallback();
    });
  });
  /* Native share (added 26 Nov 2026): navigator.share, else copy link. */
  document.querySelectorAll('[data-share]').forEach(function(b){
    b.addEventListener('click',function(){
      var url=b.getAttribute('data-share'), title=b.getAttribute('data-share-title')||document.title;
      function copyFallback(){
        if(navigator.clipboard&&navigator.clipboard.writeText){ navigator.clipboard.writeText(url).then(function(){showToast('Link copied — share it anywhere');},function(){}); }
        else showToast('Copy this link: '+url);
      }
      if(navigator.share){ navigator.share({title:title, url:url}).catch(function(){ /* user cancelled */ }); }
      else copyFallback();
    });
  });
})();
</script>'''

# Per-app Download tracking (added 25 Nov 2026): every Download click sends a
# GA4 'download_click' event with the app name + slug, so GA4 can show WHICH
# app was downloaded. Buttons carry data-app-slug/data-app-name; homepage and
# related cards fall back to the closest article's data-slug + h3 text.
TRACK_JS = '''<script>
(function(){
  function track(btn){
    var slug = btn.getAttribute('data-app-slug');
    var name = btn.getAttribute('data-app-name');
    var card = btn.closest('article[data-slug]');
    if(!slug && card) slug = card.getAttribute('data-slug');
    if(!name && card){ var h = card.querySelector('h3'); if(h) name = h.textContent.replace(/\\s+/g,' ').trim(); }
    if(window.gtag){ gtag('event','download_click',{app_name: name||'unknown', app_slug: slug||'unknown', page_path: location.pathname}); }
  }
  document.querySelectorAll('a.btn-dl, a[data-app-slug]').forEach(function(b){
    b.addEventListener('click', function(){ track(b); });
  });
})();
</script>'''

def head(title, desc, canonical, jsonld):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{esc(canonical)}">
<meta name="author" content="All Yono Games">
<meta name="theme-color" content="#b3122e">
<meta property="og:type" content="website">
<meta property="og:site_name" content="All Yono Games">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:image" content="{DOMAIN}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{DOMAIN}/og-image.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/styles.css">
<script type="application/ld+json">
{json.dumps(jsonld, ensure_ascii=False, indent=1)}
</script>
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-RP9KQLH9FE"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-RP9KQLH9FE');
</script>
</head>
<body>'''

def disclaimer(app_name=None):
    who = f" {app_name}" if app_name else ""
    return f'''<div class="disclaimer">
      <span class="age">18+ &middot; Play Responsibly</span>
      <h3>Please read before you download</h3>
      <p>All Yono Games is an independent directory of third-party apps &mdash; we do not develop, own or operate{esc(who)}. Download buttons lead to the app&rsquo;s own official page via a referral link. Real-money games involve financial risk: you can lose money you deposit, there is no guaranteed winning, bonus or income, and bonuses are promotional offers set by the app that can change or be withdrawn at any time.</p>
      <p>These apps are strictly for users aged 18 and above. Real-money gaming is restricted or prohibited in several Indian states, including Andhra Pradesh, Telangana, Assam, Odisha, Nagaland and Sikkim &mdash; if you live in a restricted state, do not download or play. <b>Not affiliated with SBI or SBI YONO banking.</b></p>
    </div>'''

# ---------------------------------------------------------------- app pages
CAT_HI = {"Rummy": "रम्मी", "Slots": "स्लॉट्स", "Spin": "स्पिन", "Yono": "योनो",
          "Jaiho": "जैहो", "Bingo": "बिंगो", "Arcade": "आर्केड"}
POPULAR = ["yonorummy", "yonovip", "spin777", "yono777", "rummy888",
           "bossrummy", "jaihorummy", "bingo101"]
by_slug = {a["slug"]: a for a in apps}

def related_apps(app, n=4):
    same = [a for a in by_cat[app["cat"]] if a["slug"] != app["slug"]]
    out, seen = [], {app["slug"]}
    for a in same:
        out.append(a); seen.add(a["slug"])
    for s in POPULAR:
        if len(out) >= n:
            break
        if s not in seen:
            out.append(by_slug[s]); seen.add(s)
    return out[:n]

# ---------------------------------------------------------------- unique content (2 Dec 2026)
# Google left 61 of 63 pages unindexed — the app pages were near-identical
# templates. The About paragraph + FAQs below are generated per app from
# the app's OWN data (name, category, tags, bonus figures from its card),
# so every page's text differs. No figure is invented: bonus numbers are
# parsed from the card's bonus text; apps without figures get the honest
# "shown inside the app" wording. A build-time check (see run notes)
# asserts all 66 About paragraphs and all 66 FAQ blocks are distinct.

def _hash_pick(seq, seed):
    return seq[int(md5(seed.encode()).hexdigest(), 16) % len(seq)]

def parse_bonus(bonus):
    """Pull structured figures out of a card's bonus text. Returns a dict;
    missing pieces stay None. Only figures present in the text are used."""
    d = {"joining": None, "login7": None, "deposit": None,
         "bind": None, "welcome": None, "mystery": False}
    m = re.search(r'₹\s?([\d,]+)\s+joining bonus', bonus)
    if m:
        d["joining"] = f"₹{m.group(1)} joining bonus"
    m = re.search(r'₹\s?([\d,]+)\s+FREE on registration', bonus)
    if m:
        d["joining"] = f"₹{m.group(1)} free on registration"
    m = re.search(r'₹\s?([\d,]+)\s+7-day login bonus', bonus)
    if m:
        d["login7"] = f"₹{m.group(1)} 7-day login bonus"
    m = re.search(r'(\d+)%\s*(?:cashback|extra) on first deposit', bonus)
    if m:
        d["deposit"] = f"{m.group(1)}% cashback on the first deposit"
    m = re.search(r'(\d+)%\s*extra on deposit', bonus)
    if m and not d["deposit"]:
        d["deposit"] = f"{m.group(1)}% extra on the first deposit"
    m = re.search(r'(\d+)%[–-](\d+)% first deposit bonus', bonus)
    if m:
        d["deposit"] = f"{m.group(1)}%–{m.group(2)}% bonus on the first deposit"
    m = re.search(r'first deposit bonus up to (\d+)%', bonus)
    if m:
        d["deposit"] = f"up to {m.group(1)}% bonus on the first deposit"
    m = re.search(r'first deposit rebate up to (\d+)%', bonus)
    if m:
        d["deposit"] = f"up to {m.group(1)}% rebate on the first deposit"
    m = re.search(r'up to (\d+)% bonus on first deposit', bonus)
    if m and not d["deposit"]:
        d["deposit"] = f"up to {m.group(1)}% bonus on the first deposit"
    m = re.search(r'(\d+)% first deposit bonus', bonus)
    if m and not d["deposit"]:
        d["deposit"] = f"{m.group(1)}% bonus on the first deposit"
    m = re.search(r'Bind mobile & get ₹\s?([\d,]+)[–-]([\d,]+)', bonus)
    if m:
        d["bind"] = f"₹{m.group(1)}–{m.group(2)} free on binding your mobile number"
    m = re.search(r'₹\s?([\d,]+)[–-]([\d,]+)\s+cash on binding mobile', bonus)
    if m:
        d["bind"] = f"₹{m.group(1)}–{m.group(2)} cash on binding your mobile number"
    m = re.search(r'₹\s?([\d,]+)[–-]([\d,]+)\s+FREE sign-up bonus', bonus)
    if m:
        d["welcome"] = f"free sign-up bonus of ₹{m.group(1)}–{m.group(2)}"
    m = re.search(r'₹\s?([\d,]+)[–-]([\d,]+)\s+welcome bonus', bonus)
    if m:
        d["welcome"] = f"welcome bonus of ₹{m.group(1)}–{m.group(2)}"
    m = re.search(r'[Ww]elcome bonus up to ₹\s?([\d,]+)', bonus)
    if m:
        d["welcome"] = f"welcome bonus of up to ₹{m.group(1)}"
    m = re.search(r'Up to ₹\s?([\d,]+) (?:FREE|welcome bonus)', bonus)
    if m and not d["welcome"]:
        d["welcome"] = f"free bonus of up to ₹{m.group(1)} for new users"
    if "mystery bonus" in bonus.lower():
        d["mystery"] = True
    return d

CAT_PLAY = {
    "Rummy": [
        "{name} is a rummy app where you play points rummy, pool rummy and deals rummy against real players on your phone.",
        "{name} brings classic Indian rummy to Android — make sets and sequences, declare first, and take the pot.",
        "{name} is built for rummy players: quick tables, real opponents, and cash games that start with a small entry.",
        "In {name} you play rummy the usual way — 13 cards, sets and sequences, and the fastest valid declaration wins the table.",
    ],
    "Slots": [
        "{name} is a slots app with spinning reels, free-spin rounds and jackpot games you can open straight from the lobby.",
        "{name} packs slot machines of many themes into one app — spin, match the symbols, and chase the jackpot rounds.",
        "In {name} you spin the reels for cash prizes, with bonus rounds and free spins unlocking as you play.",
        "{name} is a slots lobby: pick a machine, set your spin, and the reels decide the win.",
    ],
    "Spin": [
        "{name} is a spin-wheel app built around jackpot spins, lucky draws and quick reward rounds.",
        "In {name} you spin the wheel and win what it lands on — bonus cash, free spins or jackpot entries.",
        "{name} centres on spin wheels: every spin is a chance at bonus cash or a jackpot entry, with new rounds through the day.",
        "{name} is a spin game where the wheel decides — tap to spin, collect the reward it stops on, and come back for the next round.",
    ],
    "Yono": [
        "{name} is one of the Yono-branded game apps — a multi-game lobby with rummy, slots and spin games inside one download.",
        "{name} brings the Yono lobby to Android: cards, slots and spin wheels in a single app, with one wallet for everything.",
        "In {name} you get the Yono multi-game lobby — rummy tables, slot machines and spin wheels behind one login.",
    ],
    "Jaiho": [
        "{name} is one of the Jaiho-branded apps — a game lobby with slots, arcade games and card tables under one brand.",
        "{name} belongs to the Jaiho family of apps, with its own lobby of slots and arcade games and its own bonus.",
        "In {name} you play inside the Jaiho lobby: slots, arcade games and card games, each with its own tables and rewards.",
    ],
    "Bingo": [
        "{name} is a bingo app — buy a ticket, mark the numbers as they are called, and complete a line or a full house to win.",
        "In {name} you play bingo against other players: tickets, called numbers, and prizes for lines and full houses.",
    ],
    "Arcade": [
        "{name} is an arcade lobby that bundles many small games — slots, card games, spin wheels and more — in one download.",
        "{name} packs a whole arcade into one app: slots, rummy tables, spin wheels and mini-games behind a single login.",
        "In {name} you pick from a lobby of mini-games instead of one game — slots, cards, spins and arcade rounds in one place.",
    ],
}

CAT_BONUS_NOTE = {
    "Rummy": "Rummy apps here usually add daily login rewards and referral bonuses on top of the joining offer.",
    "Slots": "Slots apps here usually add free spins and jackpot rounds once you are inside the lobby.",
    "Spin": "Spin apps here usually add extra spins and mystery rewards on the wheel through the day.",
    "Yono": "Yono apps here usually add a 7-day login bonus on top of the joining offer.",
    "Jaiho": "Jaiho apps here usually add family-wide login rewards on top of the joining offer.",
    "Bingo": "Bingo apps here usually add free tickets for new players on top of the joining offer.",
    "Arcade": "Arcade lobbies here usually add rewards across the mini-games in the lobby.",
}

def bonus_detail(app):
    """One sentence describing this app's bonus from its own figures."""
    b = parse_bonus(app["bonus"])
    if b["joining"] and b["login7"] and b["deposit"]:
        s = (f"New players get {b['joining']} when they register, {b['login7']} more "
             f"across 7 days of logins, and {b['deposit']}.")
    elif b["joining"] and b["deposit"]:
        if b["joining"].endswith("on registration"):
            s = f"New players get {b['joining']}, plus {b['deposit']}."
        else:
            s = f"New players get {b['joining']} on registration, plus {b['deposit']}."
    elif b["welcome"] and b["deposit"]:
        s = f"New players can get a {b['welcome']}, with {b['deposit']}."
    elif b["bind"] and b["deposit"]:
        s = f"After installing, you get {b['bind']}, plus {b['deposit']}."
    elif b["bind"]:
        s = f"After installing, you get {b['bind']}."
    elif b["welcome"]:
        s = f"New players can get a {b['welcome']}."
    elif b["joining"]:
        s = f"New players get {b['joining']}."
    else:
        s = (f"The sign-up bonus is shown inside the app when you register and is credited "
             f"to new accounts after mobile verification; {CAT_BONUS_NOTE[app['cat']]}")
    if b["mystery"]:
        s = s.rstrip(".") + " — a mystery bonus is also listed for this app."
    return s

def about_text(app, rel):
    """3-sentence unique description: gameplay + bonus figures + closer."""
    name, cat = app["name"], app["cat"]
    s1 = _hash_pick(CAT_PLAY[cat], app["slug"] + ":play").format(name=name)
    s2 = bonus_detail(app)
    s3 = _hash_pick([
        (f"Winnings can be withdrawn once your balance reaches {app['min_wd']}, to UPI or a bank account after the app's verification steps."
         if app['min_wd'].startswith("₹") else
         "Withdrawal limits are set by the app — check the minimum withdrawal inside the app before you play."),
        (f"It runs on Android as an APK download, and the minimum withdrawal is {app['min_wd']}."
         if app['min_wd'].startswith("₹") else
         "It runs on Android as an APK download; withdrawal details are shown inside the app."),
        f"If you like {name}, {rel['name']} is the closest alternative in the same {cat} list.",
        "The app is 18+ only, and the offer shown inside the app at sign-up is the one that applies.",
        f"{name} sits in the {cat} collection on this site — compare it with {rel['name']} before you pick one.",
    ], app["slug"] + ":close")
    return f"{s1} {s2} {s3}"

CAT_FAQ = {
    "Rummy": ("Which rummy games can I play in {name}?",
              "Points rummy, pool rummy and deals rummy are the usual formats in rummy apps like {name}. Tables run against real players, and you can start with practice tables before joining cash games. The exact formats inside the app can change between versions."),
    "Slots": ("Do I need to deposit to play slots in {name}?",
              "No — you can open the app and look around the slots lobby after registering. Depositing is only needed if you want to play cash spins. {name} credits the sign-up bonus shown at registration to new accounts, and the minimum withdrawal is {min_wd}."),
    "Spin": ("How do spins work in {name}?",
              "You spin the wheel in the app and win whatever it lands on — bonus cash, free spins or jackpot entries. {name} runs spin rounds through the day, and the sign-up bonus is credited after registration."),
    "Yono": ("Is {name} the official Yono app?",
              "No. {name} is a third-party gaming app that uses the Yono name — it is not SBI's YONO banking app and is not affiliated with SBI. Download it only from the official page linked here."),
    "Jaiho": ("Is {name} part of the Jaiho family?",
              "Yes — {name} is one of the Jaiho-branded apps in this directory. Each Jaiho app is a separate download with its own bonus and its own link, so install the one you want from this page."),
    "Bingo": ("How do I play bingo in {name}?",
              "Buy a bingo ticket inside the app, mark numbers as they are called, and complete a line or a full house to win. New users get the sign-up bonus shown at registration, and the minimum withdrawal is {min_wd}."),
    "Arcade": ("What games are inside the {name} lobby?",
               "{name} is an arcade lobby, so it bundles several small games — slots, card games, spin wheels and more — in one app. The exact games list changes between versions, so check the lobby after installing."),
}

def cat_faq(app):
    q, a = CAT_FAQ[app["cat"]]
    return (q.format(name=app["name"]),
            a.format(name=app["name"], min_wd=app["min_wd"]))

def claim_faq(app):
    return (f"How do I claim the bonus in {app['name']}?",
            f"Register with your mobile number inside the app after installing it. "
            f"{bonus_detail(app)} The offer shown inside the app at sign-up is the one that applies.")

def withdraw_faq(app):
    b = parse_bonus(app["bonus"])
    extra = ""
    if b["login7"]:
        extra = f" The {b['login7']} also adds to your balance once claimed."
    if not app['min_wd'].startswith("₹"):
        return (f"What is the minimum withdrawal in {app['name']}?",
                f"The minimum withdrawal is shown inside the app — check it there before you play. "
                f"Winnings can be withdrawn to your bank account or UPI after completing the app's verification steps.{extra}")
    return (f"What is the minimum withdrawal in {app['name']}?",
            f"{app['min_wd']}. Winnings can be withdrawn to your bank account or UPI after "
            f"completing the app's verification steps.{extra}")

def build_app_page(app, idx):
    name, cat, slug = app["name"], app["cat"], app["slug"]
    cat_slug = CAT_SLUG[cat]
    canonical = f"{DOMAIN}/apps/{slug}.html"
    has_amount = "₹" in app["bonus"]
    short = short_bonus(app["bonus"])
    # Long-tail keywords (26 Nov 2026): prefer a title with "Promo Code"
    # when it fits in 75 chars, else the previous title. Same for the
    # description — "promo code" is added only when the desc stays <=155.
    if has_amount:
        title = None
        for cand in (f"{name} APK Download – Promo Code & {short} | All Yono Games",
                     f"{name} APK Download – {short} | All Yono Games",
                     f"{name} APK Download – {short}"):
            if len(cand) <= 75:
                title = cand
                break
        if title is None:
            title = trunc_words(f"{name} APK Download – {short}", 72)
        desc_bonus = short
    else:
        title = None
        for cand in (f"{name} APK Download – Promo Code & Sign-Up Bonus | All Yono Games",
                     f"{name} APK Download – Sign-Up Bonus & Min Withdrawal | All Yono Games",
                     f"{name} APK Download – Sign-Up Bonus & Min Withdrawal"):
            if len(cand) <= 75:
                title = cand
                break
        if title is None:
            title = trunc_words(f"{name} APK Download – Sign-Up Bonus", 72)
        desc_bonus = "Sign-up bonus credited after registration"
    wd_txt = (f"Min. withdrawal {app['min_wd']}." if app['min_wd'].startswith("₹")
              else "Withdrawal details in app.")
    desc = (f"Download {name} APK for Android. {desc_bonus}. "
            f"Latest promo codes on Telegram. "
            f"{wd_txt} {cat} app | All Yono Games.")
    if len(desc) > 155:
        desc = (f"Download {name} APK for Android. {desc_bonus}. "
                f"{wd_txt} {cat} app | All Yono Games.")
    assert len(desc) <= 155, f"desc too long ({len(desc)}): {desc}"
    h1 = f"{name} Download — APK, Bonus & Withdrawal"
    link = app["link"]

    faqs = [
        (f"What is the sign-up bonus in {name}?",
         f"{bonus_sentence(app['bonus'])} The offer shown inside the app at sign-up is the one "
         f"that applies. Last checked: {app['checked']}."),
        withdraw_faq(app),
        claim_faq(app),
        cat_faq(app),
    ]
    faq_html = "\n".join(
        f'''      <details>
        <summary>{esc(q)}</summary>
        <div class="a">{a}</div>
      </details>''' for q, a in faqs)

    rel = related_apps(app)
    about = about_text(app, rel[0])
    rel_cards = "\n".join(
        f'''<article class="card" data-slug="{esc(r['slug'])}" data-name="{esc(r['slug'])}">
      <div class="card-top">
        {tile(r)}
        <div class="card-head">
          <h3><a class="app-link" href="/apps/{esc(r['slug'])}.html">{esc(r['name'])}</a> <span class="cat">{esc(r['cat'])}</span></h3>
        </div>
      </div>
      <p class="bonus">{GIFT_SVG}<span>{esc(r['bonus'])}</span></p>
      <p class="meta-row">{WALLET_SVG}<span class="wd">Min. Withdraw <b>{esc(r['min_wd'])}</b></span><span class="sep" aria-hidden="true"></span><span>Android APK</span></p>
      <div class="card-actions">
        <a class="btn btn-dl" href="{esc(r['link'])}" target="_blank" rel="noopener sponsored" data-app-slug="{esc(r['slug'])}" data-app-name="{esc(r['name'])}">{DL_SVG}Download</a>
        <button class="btn btn-copy" type="button" data-copy="{esc(r['link'])}" data-label="Copy link" aria-label="Copy {esc(r['name'])} link">{COPY_SVG}Copy link</button>
        {share_btn(DOMAIN + '/apps/' + r['slug'] + '.html', r['name'] + ' APK Download | All Yono Games')}
      </div>
    </article>''' for r in rel)

    bonus_claim = ""
    if has_amount:
        bonus_claim = (f"<p>The offer listed for {esc(name)} is: {esc(app['bonus'])} "
                       f"The offer shown inside the app at sign-up is the one that applies "
                       f"&mdash; amounts and terms are set by the app and can change.</p>")
    else:
        bonus_claim = (f"<p>The sign-up bonus is credited in the app after registration. "
                       f"The offer shown inside the app at sign-up is the one that applies "
                       f"&mdash; amounts and terms are set by the app and can change.</p>")

    hindi_bonus = f" इस ऐप पर साइन-अप बोनस: {short}।" if has_amount else ""
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
                {"@type": "ListItem", "position": 2, "name": f"{cat} Apps",
                 "item": f"{DOMAIN}/category/{cat_slug}/"},
                {"@type": "ListItem", "position": 3, "name": name, "item": canonical}]},
            {"@type": "SoftwareApplication", "name": name,
             "applicationCategory": "GameApplication", "operatingSystem": "Android",
             "url": canonical,
             "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR"}},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer",
                                    "text": re.sub(r'<[^>]+>', '', a).replace('&mdash;', '—')}}
                for q, a in faqs]},
        ],
    }

    return f'''{head(title, desc, canonical, jsonld)}
{header()}
<main class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span class="sep">›</span><a href="/category/{cat_slug}/">{esc(cat)} Apps</a><span class="sep">›</span><span>{esc(name)}</span></nav>

  <section class="app-hero">
    {tile(app, big=True)}
    <div>
      <h1>{esc(h1)}</h1>
      <p class="lede">{esc(name)} is a {esc(cat)} app in the All Yono Games collection. {esc(bonus_sentence(app['bonus']))} {'The minimum withdrawal is ' + esc(app['min_wd']) + '.' if app['min_wd'].startswith('₹') else 'Check the minimum withdrawal inside the app.'} Download it from the official page below &mdash; no fake links.</p>
      <div class="app-cta">
        <a class="btn btn-dl" href="{esc(link)}" target="_blank" rel="noopener sponsored" data-app-slug="{esc(slug)}" data-app-name="{esc(name)}">{DL_SVG}Download {esc(name)}</a>
        <button class="btn btn-copy" type="button" data-copy="{esc(link)}" data-label="Copy link" aria-label="Copy {esc(name)} link">{COPY_SVG}Copy link</button>
        {share_btn(canonical, title)}
      </div>
      <p class="checked-line">Bonus checked: {app['checked']} &middot; Min. withdrawal {esc(app['min_wd'])} &middot; Android APK &middot; 18+ only</p>
    </div>
  </section>

  <section class="block">
    <h2>About {esc(name)}</h2>
    <div class="prose">
      <p>{esc(about)}</p>
    </div>
  </section>

  <section class="block">
    <h2>{esc(name)} at a glance</h2>
    <div class="spec-wrap">
      <table class="spec">
        <tr><th>App</th><td>{esc(name)}</td></tr>
        <tr><th>Category</th><td><a href="/category/{cat_slug}/">{esc(cat)} apps</a></td></tr>
        <tr><th>Sign-up bonus</th><td>{esc(app['bonus'])} <span class="mini-note">(last checked {app['checked']})</span></td></tr>
        <tr><th>Minimum withdrawal</th><td>{esc(app['min_wd'])}</td></tr>
        <tr><th>Platform</th><td>Android (APK)</td></tr>
        <tr><th>Download</th><td><a href="{esc(link)}" target="_blank" rel="noopener sponsored" data-app-slug="{esc(slug)}" data-app-name="{esc(name)}">Official download page &nearr;</a></td></tr>
      </table>
    </div>
  </section>

  <section class="block">
    <h2>How to download &amp; install {esc(name)}</h2>
    <ol class="steps-list">
      <li>Tap the <b>Download</b> button above &mdash; it opens {esc(name)}&rsquo;s official page through our link.</li>
      <li>Download the APK file from the official page.</li>
      <li>If your phone asks, allow &ldquo;Install unknown apps&rdquo; for your browser, then open the downloaded APK.</li>
      <li>Install the app and open it.</li>
      <li>Register with your mobile number &mdash; your sign-up bonus is applied to the new account.</li>
    </ol>
  </section>

  <section class="block">
    <h2>How to claim the bonus in {esc(name)}</h2>
    <div class="prose">
      <p>Register with your mobile number inside the app after installing it.</p>
      {bonus_claim}
      <p>Many apps also add a 7-day login bonus and cashback on the first deposit on top of the joining bonus &mdash; check what {esc(name)} shows you at sign-up.</p>
    </div>
  </section>

  <section class="block">
    <h2>How to withdraw from {esc(name)}</h2>
    <div class="prose">
      <p>{'The minimum withdrawal in ' + esc(name) + ' is ' + esc(app['min_wd']) + '.' if app['min_wd'].startswith('₹') else 'The minimum withdrawal in ' + esc(name) + ' is shown inside the app — check it there before you play.'} Winnings can be withdrawn to your bank account or UPI after completing the app&rsquo;s verification steps. Withdrawal timing and limits are set by the app &mdash; check them inside the app before you play.</p>
    </div>
  </section>

  <section class="block">
    <h2>{esc(name)} in Hindi</h2>
    <div class="prose">
      <p lang="hi">{esc(name)} डाउनलोड करें और साइन-अप बोनस पाएं। {esc(name)} एक {CAT_HI[cat]} ऐप है और {'इसमें न्यूनतम निकासी ' + esc(app['min_wd']) + ' है।' if app['min_wd'].startswith('₹') else 'न्यूनतम निकासी ऐप के अंदर देखें।'}{hindi_bonus} ऊपर दिए गए Download बटन पर टैप करें, ऐप इंस्टॉल करें और अपने मोबाइल नंबर से रजिस्टर करें &mdash; बोनस आपके नए खाते में मिलेगा। ऐप के अंदर साइन-अप के समय दिखाया गया ऑफर ही लागू होता है। यह ऐप सिर्फ 18 साल से ऊपर के लोगों के लिए है &mdash; ज़िम्मेदारी से खेलें, पैसे हारने का खतरा होता है।</p>
    </div>
  </section>

  <section class="block">
    <h2>Frequently asked questions</h2>
    <div class="faq">
{faq_html}
    </div>
  </section>

  <section class="block">
    <h2>More {esc(cat)} apps</h2>
    <div class="grid">
{rel_cards}
    </div>
    <p class="mini-note"><a href="/category/{cat_slug}/">All {esc(cat)} apps &rarr;</a> &nbsp;&middot;&nbsp; <a href="/">All 66 apps &rarr;</a></p>
  </section>

  <section class="block">
    <h2>Disclaimer</h2>
    {disclaimer(name)}
  </section>
</main>
{footer()}
{COPY_JS}
{TRACK_JS}
</body>
</html>
'''

# ---------------------------------------------------------------- category pages
CAT_GUIDE = {
    "Rummy": "Rummy is a game of skill, but every app here still involves real money &mdash; compare the joining bonus and the 7-day login bonus on each card, and check the withdrawal steps inside the app before you deposit.",
    "Slots": "Slots apps are chance-based spinners and jackpot games. Bonuses here are mostly joining + login bonuses &mdash; read the wagering terms inside the app, because a bonus is not withdrawable cash until its conditions are met.",
    "Spin": "Spin apps centre on spin wheels and jackpot spins. Most offer a small joining bonus plus a 7-day login bonus &mdash; the exact offer is printed on each card.",
    "Yono": "Yono-branded apps are the core of this directory &mdash; the three apps here are the ones most people search for first. Compare their joining and login bonuses before picking one.",
    "Jaiho": "Jaiho is a family of apps (slots, arcade and rummy) under one brand. Each Jaiho app has its own bonus and its own download link &mdash; they are separate apps, not one app.",
    "Bingo": "Bingo101 is the only bingo app in this directory right now. It offers up to &#8377;100 free for new users, with a &#8377;100 minimum withdrawal like the rest of the list.",
    "Arcade": "Arcade apps bundle many small games &mdash; slots, card games, spin wheels and more &mdash; inside one lobby. Check the games list inside the app after installing, because the lobby changes between versions.",
}

def build_category_page(cat):
    cat_slug = CAT_SLUG[cat]
    members = by_cat[cat]
    n = len(members)
    canonical = f"{DOMAIN}/category/{cat_slug}/"
    names = [a["name"] for a in members]
    shown = ", ".join(names[:5]) + (" and more" if n > 5 else "")
    title = f"Best Yono {cat} Apps – {n} Apps with Bonus & Download Links | All Yono Games"
    if len(title) > 75:
        title = f"Yono {cat} Apps – {n} Apps with Bonus & Download Links | All Yono Games"
    desc = (f"Yono {cat} apps — {shown}. Bonuses per app. "
            f"Checked {CHECKED}.")
    assert len(desc) <= 155, f"cat desc too long ({len(desc)}): {desc}"
    cards_html = "\n".join(
        f'''<article class="card" data-slug="{esc(a['slug'])}" data-name="{esc(a['slug'])}" data-tags="{esc(a['tags'])}">
      <div class="card-top">
        {tile(a)}
        <div class="card-head">
          <h3><a class="app-link" href="/apps/{esc(a['slug'])}.html">{esc(a['name'])}</a> <span class="cat">{esc(a['cat'])}</span></h3>
        </div>
      </div>
      <p class="bonus">{GIFT_SVG}<span>{esc(a['bonus'])}</span></p>
      <p class="meta-row">{WALLET_SVG}<span class="wd">Min. Withdraw <b>{esc(a['min_wd'])}</b></span><span class="sep" aria-hidden="true"></span><span>Android APK</span></p>
      <div class="card-actions">
        <a class="btn btn-dl" href="{esc(a['link'])}" target="_blank" rel="noopener sponsored" data-app-slug="{esc(a['slug'])}" data-app-name="{esc(a['name'])}">{DL_SVG}Download</a>
        <button class="btn btn-copy" type="button" data-copy="{esc(a['link'])}" data-label="Copy link" aria-label="Copy {esc(a['name'])} link">{COPY_SVG}Copy link</button>
        {share_btn(DOMAIN + '/apps/' + a['slug'] + '.html', a['name'] + ' APK Download | All Yono Games')}
      </div>
    </article>''' for a in members)
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
                {"@type": "ListItem", "position": 2, "name": f"{cat} Apps", "item": canonical}]},
            {"@type": "ItemList", "name": f"Yono {cat} Apps",
             "numberOfItems": n,
             "itemListElement": [
                 {"@type": "ListItem", "position": i + 1, "item": {
                     "@type": "SoftwareApplication", "name": a["name"],
                     "applicationCategory": "GameApplication", "operatingSystem": "Android",
                     "url": f"{DOMAIN}/apps/{a['slug']}.html"}}
                 for i, a in enumerate(members)]},
        ],
    }
    return f'''{head(title, desc, canonical, jsonld)}
{header()}
<main class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span class="sep">›</span><span>{esc(cat)} Apps</span></nav>

  <section class="app-hero">
    <div>
      <h1>Yono {esc(cat)} Apps</h1>
      <p class="lede">This page lists all {n} {esc(cat.lower())} app{'s' if n != 1 else ''} in the All Yono Games directory &mdash; including {esc(shown)}. Each card shows the sign-up bonus listed for that app and the minimum withdrawal where listed. Tap Download on any card to open that app&rsquo;s official page through our link, or open its app page for the bonus, install steps and withdrawal details.</p>
      <p class="checked-line">{n} app{'s' if n != 1 else ''} &middot; Bonuses checked: {CHECKED} &middot; 18+ only</p>
    </div>
  </section>

  <section class="block">
    <h2>All {esc(cat)} apps ({n})</h2>
    <div class="grid">
{cards_html}
    </div>
    <p class="mini-note"><a href="/">&larr; All 66 apps</a></p>
  </section>

  <section class="block">
    <h2>About {esc(cat)} apps</h2>
    <div class="about-card">
      <p>{CAT_GUIDE[cat]}</p>
      <p>Bonuses are promotional offers set by each app and can change &mdash; the offer shown inside the app at sign-up is the one that applies. All apps here are 18+ only, and real-money gaming is restricted in Andhra Pradesh, Telangana, Assam, Odisha, Nagaland and Sikkim. <b>Not affiliated with SBI or SBI YONO banking.</b></p>
    </div>
  </section>

  <section class="block">
    <h2>Disclaimer</h2>
    {disclaimer()}
  </section>
</main>
{footer()}
{COPY_JS}
{TRACK_JS}
</body>
</html>
'''

# ---------------------------------------------------------------- promo codes page
# Source of truth: the Telegram promo monitor log. Only codes the monitor
# actually posted (most recent ~15 distinct, newest first). The user's own
# referral codes are EXCLUDED — a referral code is not a promo code and
# showing it as one makes users enter a code that fails in the app.
MONITOR_DIR = os.path.normpath(os.path.join(ROOT, "..", "telegram-promo-monitor"))
PROMO_MAX = 15
PROMO_LOG_RE = re.compile(
    r'\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\] NEW (?:new|backfill) msg (\d+): '
    r'codes=(\[[^\]]*\]) app=(\S+)')

def load_promo_codes():
    """Parse monitor.log -> [{code, app_slug, app_name, date}] newest first.
    Returns [] when the log is missing or has no usable codes."""
    import ast as _ast
    import datetime as _dt
    own = set()
    try:
        with open(os.path.join(MONITOR_DIR, "app-links.json"), encoding="utf-8") as f:
            for a in json.load(f):
                m = re.search(r'[?&]code=([A-Za-z0-9]+)', a.get("referral_link") or "")
                if m:
                    own.add(m.group(1).upper())
    except (OSError, ValueError):
        pass
    rows = []
    seen_msg = set()
    # Codes the OLD monitor extractor mixed into the log that are NOT promo
    # codes (user rule, 26 Nov 2026): PROSAFEBET is a brand word, the rest
    # are the SOURCE's URL ?code= referral codes (from App Link URLs), not
    # text promo codes. Never show a referral code as a promo code.
    BAD_CODES = {"PROSAFEBET", "E7425JBK1ZZ", "3SME74RZ", "GTGEB14829", "T1XW7UW64EX"}
    try:
        with open(os.path.join(MONITOR_DIR, "monitor.log"), encoding="utf-8") as f:
            for line in f:
                m = PROMO_LOG_RE.match(line)
                if not m:
                    continue
                ts, mid, codes_s, app_slug = m.groups()
                if mid in seen_msg:
                    continue
                seen_msg.add(mid)
                try:
                    codes = _ast.literal_eval(codes_s)
                except (ValueError, SyntaxError):
                    continue
                rows.append((ts, codes, app_slug))
    except OSError:
        return []
    rows.sort(key=lambda r: r[0], reverse=True)
    out, seen_codes = [], set()
    for ts, codes, app_slug in rows:
        if len(out) >= PROMO_MAX:
            break
        # Log timestamps are UTC; display the date in IST (UTC+5:30).
        dt = _dt.datetime.strptime(ts, "%Y-%m-%d %H:%M:%S") + _dt.timedelta(hours=5, minutes=30)
        date_str = dt.strftime("%d %b %Y")
        app = by_slug.get(app_slug)
        for c in codes:
            if len(out) >= PROMO_MAX:
                break
            if not c or c.upper() in seen_codes or c.upper() in own or c.upper() in BAD_CODES:
                continue
            seen_codes.add(c.upper())
            out.append({"code": c, "app_slug": app_slug if app else None,
                        "app_name": app["name"] if app else None, "date": date_str})
    return out

def build_promo_page(codes):
    canonical = f"{DOMAIN}/promo-codes/"
    title = "Aajche Promo Codes – Today's Yono Promo Codes | All Yono Games"
    now_ist = __import__("datetime").datetime.now(
        __import__("datetime").timezone.utc) + __import__("datetime").timedelta(hours=5, minutes=30)
    updated = now_ist.strftime("%d %b %Y")
    desc = ("Latest Yono promo codes posted on our Telegram channel. Copy a code, "
            f"open the app and enter it to claim the bonus. Updated {updated}.")
    assert len(title) <= 75, f"promo title too long ({len(title)})"
    assert len(desc) <= 155, f"promo desc too long ({len(desc)})"
    if codes:
        rows_html = "\n".join(
            f'''      <div class="promo-row">
        <code class="code-chip">{esc(c["code"])}</code>
        <span class="promo-app">{f'<a href="/apps/{esc(c["app_slug"])}.html">{esc(c["app_name"])}</a>' if c["app_name"] else "&mdash;"}</span>
        <span class="promo-date">Posted {esc(c["date"])}</span>
        <button class="btn btn-copy" type="button" data-copy="{esc(c["code"])}" data-label="Copy code" aria-label="Copy code {esc(c["code"])}">{COPY_SVG}Copy code</button>
      </div>''' for c in codes)
        list_html = f'''<div class="promo-list">
{rows_html}
    </div>'''
        empty_html = ""
    else:
        list_html = ""
        empty_html = (f'''<div class="about-card"><p><b>No codes posted yet today.</b> New promo codes appear here as soon as they are posted on our Telegram channel &mdash; join <a href="{TG}" target="_blank" rel="noopener">@pcearningwala</a> to get them first.</p></div>''')
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
                {"@type": "ListItem", "position": 2, "name": "Promo Codes", "item": canonical}]},
        ],
    }
    return f'''{head(title, desc, canonical, jsonld)}
{header()}
<main class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span class="sep">›</span><span>Promo Codes</span></nav>

  <section class="app-hero">
    <div>
      <h1>Aajche Promo Codes</h1>
      <p class="lede">Today&rsquo;s latest Yono promo codes, copied as posted on our Telegram channel. Copy a code, open the app it belongs to and enter the code inside the app to claim the bonus. Codes expire &mdash; the newest ones are at the top.</p>
      <p class="checked-line">Updated {esc(updated)} &middot; Source: Telegram @pcearningwala &middot; 18+ only</p>
      <div class="app-cta">
        <a class="btn btn-tg" href="{TG}" target="_blank" rel="noopener">{TG_SVG}Join Telegram for new codes</a>
      </div>
    </div>
  </section>

  <section class="block">
    <h2>Latest promo codes ({len(codes)})</h2>
{list_html}
{empty_html}
    <p class="mini-note">Codes are copied exactly as posted on our Telegram channel. A code works only in the app it was posted for, and some codes expire quickly &mdash; if a code does not work, it has likely expired. For the newest codes the moment they drop, join <a href="{TG}" target="_blank" rel="noopener">@pcearningwala</a>.</p>
  </section>

  <section class="block">
    <h2>How to use a promo code</h2>
    <ol class="steps-list">
      <li>Copy the code from the list above.</li>
      <li>Open the app the code belongs to (tap its name to go to the app page).</li>
      <li>Find the promo / redeem / bonus section inside the app and paste the code.</li>
      <li>The bonus is credited to that app account &mdash; the offer shown inside the app at the time is the one that applies.</li>
    </ol>
  </section>

  <section class="block">
    <h2>Disclaimer</h2>
    {disclaimer()}
  </section>
</main>
{footer()}
{COPY_JS}
{TRACK_JS}
</body>
</html>
'''

# ---------------------------------------------------------------- styles.css
css = re.search(r'<style>(.*?)</style>', src, re.S).group(1)
INNER_CSS = '''
/* ---------- inner pages (app + category) ---------- */
.brand-spade{display:grid;place-items:center;width:100%;height:100%;background:linear-gradient(140deg,#0d7a4a,#14532d);color:#fff;font-size:1.35rem;line-height:1}
.crumbs{font-size:.86rem;color:var(--ink-3);font-weight:600;margin:20px 0 0}
.crumbs a{color:var(--ink-2);text-decoration:none}
.crumbs a:hover{color:var(--brand);text-decoration:underline}
.crumbs .sep{margin:0 6px;color:var(--ink-3)}
.app-hero{display:flex;gap:20px;align-items:flex-start;margin:22px 0 8px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:26px;box-shadow:var(--shadow)}
@media(max-width:640px){.app-hero{flex-direction:column;padding:20px}}
.logo-lg{width:88px;height:88px;border-radius:22px;flex:none}
.logo-lg .mono{font-size:1.8rem}
.app-hero h1{font-size:clamp(1.6rem,4vw,2.3rem);font-weight:800;line-height:1.08}
.app-hero .lede{margin-top:10px;color:var(--ink-2);font-weight:500;max-width:680px}
.app-cta{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}
.app-cta .btn-dl{flex:0 1 auto;padding:0 26px}
.btn-copy{background:var(--surface-2);color:var(--ink);border:1.5px solid var(--line)}
.btn-copy:hover{border-color:var(--ink-3)}
.btn-share{background:var(--surface-2);color:var(--ink);border:1.5px solid var(--line)}
.btn-share:hover{border-color:var(--brand);color:var(--brand)}
.code-chip{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-weight:700;background:var(--surface-2);border:1px solid var(--line);border-radius:8px;padding:2px 8px;word-break:break-all}
.promo-list{display:grid;gap:12px;margin-top:18px}
.promo-row{display:flex;flex-wrap:wrap;align-items:center;gap:10px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:14px 16px;box-shadow:var(--shadow)}
.promo-row .promo-app{font-weight:800}
.promo-row .promo-date{margin-left:auto;color:var(--ink-3);font-size:.85rem;font-weight:600}
.promo-row .btn{padding:0 14px;min-height:38px;font-size:.9rem}
.checked-line{margin-top:14px;font-size:.85rem;color:var(--ink-3);font-weight:600}
.spec-wrap{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);box-shadow:var(--shadow);overflow:hidden}
.spec{width:100%;border-collapse:collapse}
.spec th,.spec td{padding:13px 16px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}
.spec tr:last-child th,.spec tr:last-child td{border-bottom:0}
.spec th{width:190px;color:var(--ink-3);font-size:.82rem;text-transform:uppercase;letter-spacing:.06em}
.spec td{font-weight:600}
.steps-list{margin:18px 0 0 20px;display:grid;gap:10px;color:var(--ink-2);font-weight:500}
.steps-list li::marker{font-weight:800;color:var(--brand)}
.prose{color:var(--ink-2);font-weight:500;max-width:720px}
.prose p+p{margin-top:12px}
.app-link{text-decoration:none}
.app-link:hover{color:var(--brand);text-decoration:underline}
.mini-note{margin-top:16px;color:var(--ink-3);font-size:.88rem;font-weight:600}
'''
with open(os.path.join(ROOT, "styles.css"), "w", encoding="utf-8") as f:
    f.write(css.strip() + "\n" + INNER_CSS)

# ---------------------------------------------------------------- write pages
os.makedirs(os.path.join(ROOT, "apps"), exist_ok=True)
for i, app in enumerate(apps):
    p = os.path.join(ROOT, "apps", f"{app['slug']}.html")
    with open(p, "w", encoding="utf-8") as f:
        f.write(build_app_page(app, i))

for cat in CATS:
    d = os.path.join(ROOT, "category", CAT_SLUG[cat])
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
        f.write(build_category_page(cat))

# promo-codes/index.html is built by build_promo_codes.py (5 Dec 2026) —
# do NOT write it here, or the reference-style page gets overwritten by
# the old flat list. The sitemap entry below is kept.
promo_codes = []

# ---------------------------------------------------------------- sitemap
urls = [(DOMAIN + "/", "1.0", "weekly", "2026-12-29"),
        (DOMAIN + "/promo-codes/", "0.9", "daily", "2026-12-05")]
for cat in CATS:
    urls.append((f"{DOMAIN}/category/{CAT_SLUG[cat]}/", "0.8", "weekly", "2026-12-02"))
for app in apps:
    urls.append((f"{DOMAIN}/apps/{app['slug']}.html", "0.7", "monthly",
                 "2026-12-29" if app['slug'].startswith("diwa") else "2026-12-02"))
# Guide pages (built by build_guides.py, 5 Dec 2026) — listed here so a
# rebuild of the sitemap keeps them.
for slug, freq in (("how-to-claim-yono-promo-code", "weekly"),
                   ("789-jackpots-vs-567-slots", "weekly"),
                   ("yono-games-promo-code-today", "daily")):
    urls.append((f"{DOMAIN}/guides/{slug}.html", "0.8", freq, "2026-12-05"))
sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
for loc, pri, freq, lastmod in urls:
    sitemap += (f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{lastmod}</lastmod>\n"
                f"    <changefreq>{freq}</changefreq>\n    <priority>{pri}</priority>\n  </url>\n")
sitemap += "</urlset>\n"
with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write(sitemap)

print(f"apps: {len(apps)}")
for c in CATS:
    print(f"  category {c}: {len(by_cat[c])}")
print(f"promo codes: {len(promo_codes)}")
for c in promo_codes:
    print(f"  {c['code']} ({c['app_name'] or '—'}, {c['date']})")
print(f"sitemap urls: {len(urls)}")
print("DONE")
