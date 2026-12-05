#!/usr/bin/env python3
"""Build SEO guide pages for All Yono Games (allyonogameshub.online).

Run: python3 build_guides.py   (from workspace/deploy-allyonogames/)
Outputs: guides/how-to-claim-yono-promo-code.html
         guides/789-jackpots-vs-567-slots.html
         guides/yono-games-promo-code-today.html
Shell (head/header/footer/JS/disclaimer) is copied verbatim from
build_pages.py so guide pages match the rest of the site exactly.
Does NOT touch index.html, apps/, category/, promo-codes/ or styles.css.
Sitemap entries live in build_pages.py (it owns sitemap.xml) — re-run it
after adding a guide so the URLs survive a rebuild.
Content rule: no invented figures, no "guaranteed" claims, no fake codes.
Bonus figures come ONLY from the site's own homepage podium
(789Jackpots / 567Slots / Yono Games all list a ₹500 bonus there) and the
app pages (min. withdrawal ₹100); the exact offer shown inside the app
at sign-up is the one that applies.
"""
import json
import os
import html as H

ROOT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://allyonogameshub.online"
TG = "https://t.me/pcearningwala"
CHECKED = "05 Dec 2026"

# ---------------------------------------------------------------- shell (verbatim from build_pages.py)
CATS = ["Rummy", "Slots", "Spin", "Yono", "Jaiho", "Bingo", "Arcade"]
CAT_SLUG = {c: c.lower() for c in CATS}
CAT_NAV = "".join(
    f'<a href="/category/{CAT_SLUG[c]}/">{c}</a>' for c in CATS)

GIFT_SVG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="8" '
            'width="18" height="4"/><path d="M12 8v13M5 12v9h14v-9M12 8s-4.5.2-4.5-2.3C7.5 3.6 10 3.4 '
            '11 4.6 11.8 5.6 12 8 12 8Zm0 0s4.5.2 4.5-2.3C16.5 3.6 14 3.4 13 4.6 12.2 5.6 12 8 12 8Z"/></svg>')
TG_SVG = ('<svg viewBox="0 0 24 24" width="19" height="19" fill="currentColor" aria-hidden="true">'
          '<path d="M21.9 4.6c.2-1-.6-1.7-1.5-1.3L2.7 10c-.9.4-.9 1.6.1 1.9l4.4 1.4 1.7 5.4c.3.8 '
          '1.3 1 1.9.4l2.4-2.3 4.6 3.4c.7.5 1.8.1 2-.8l2.1-14.8ZM8.4 12.7l9.2-5.8c.2-.1.4.2.2.3l-7.7 '
          '7-.3 3-1.4-4.5Z"/></svg>')
SHARE_SVG = ('<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
             'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
             '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/>'
             '<path d="m8.6 13.5 6.8 4M15.4 6.5l-6.8 4"/></svg>')

def esc(s):
    return H.escape(str(s), quote=True)

def share_btn(url, title, label="Share"):
    return (f'<button class="btn btn-share" type="button" data-share="{esc(url)}" '
            f'data-share-title="{esc(title)}" aria-label="Share this page">{SHARE_SVG}{label}</button>')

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

def faq_html(faqs):
    import re as _re
    return "\n".join(
        f'''      <details>
        <summary>{esc(q)}</summary>
        <div class="a">{a}</div>
      </details>''' for q, a in faqs)

def faq_jsonld(faqs):
    import re as _re
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q,
         "acceptedAnswer": {"@type": "Answer",
                            "text": _re.sub(r'<[^>]+>', '', a).replace('&mdash;', '—')}}
        for q, a in faqs]}

def crumbs(*items):
    """items: list of (label, href-or-None). Last item is plain text."""
    parts = []
    for label, href in items[:-1]:
        parts.append(f'<a href="{href}">{esc(label)}</a><span class="sep">›</span>')
    parts.append(f'<span>{esc(items[-1][0])}</span>')
    return ('<nav class="crumbs" aria-label="Breadcrumb">' + "".join(parts) + '</nav>')

def guide_jsonld(canonical, name, faqs):
    return {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
                {"@type": "ListItem", "position": 2, "name": "Guides", "item": DOMAIN + "/guides/"},
                {"@type": "ListItem", "position": 3, "name": name, "item": canonical}]},
            faq_jsonld(faqs),
        ],
    }

# ---------------------------------------------------------------- page 1: how to claim
def build_how_to_claim():
    canonical = f"{DOMAIN}/guides/how-to-claim-yono-promo-code.html"
    title = "Yono Promo Code Kaise Claim Kare | All Yono Games"
    desc = ("Yono promo code kaise claim kare — step by step. Code copy karo, app "
            "kholo, Mail ya Promo Code section me paste karo. Aaj ke codes yahan dekho.")
    assert len(title) <= 60, len(title)
    assert len(desc) <= 160, len(desc)
    h1 = "Yono Promo Code Kaise Claim Kare"
    faqs = [
        ("Promo code kahan milega?",
         "Is site ke <a href=\"/promo-codes/\">promo codes page</a> par — wahan har app ke "
         "latest codes list hote hain. Naye codes sabse pehle hamare Telegram channel "
         f"<a href=\"{TG}\" target=\"_blank\" rel=\"noopener\">@pcearningwala</a> par post hote hain."),
        ("Promo code free hai?",
         "Haan — promo codes free hote hain. Code ke liye koi paise nahi leta. "
         "Agar koi aapse code ke paise maange to mat do, woh fake ho sakta hai."),
        ("Ek code kitni baar use kar sakte hain?",
         "Aam taur par ek code ek account me ek baar use hota hai. Exact rule har app "
         "ke andar dikhta hai — code daalne se pehle app me terms check kar lo."),
        ("Code paste karne ke baad bonus kab milega?",
         "Aam taur par bonus turant app account me aa jata hai. Agar na mile to app ke "
         "andar bonus ya wallet section check karo — ya code expire ho gaya hoga."),
    ]
    return f'''{head(title, desc, canonical, guide_jsonld(canonical, h1, faqs))}
{header()}
<main class="wrap">
  {crumbs(("Home", "/"), ("Guides", "/guides/"), (h1, None))}

  <section class="app-hero">
    <div>
      <h1>{esc(h1)}</h1>
      <p class="lede">Yono promo code claim karna bahut easy hai — code copy karo, app kholo, aur app ke andar paste kar do. Neeche 5 step me poora tarika diya hai. Code kaam na kare to kya karna hai, woh bhi bataya hai.</p>
      <p class="checked-line">Updated {CHECKED} &middot; 18+ only</p>
      <div class="app-cta">
        <a class="btn btn-dl" href="/promo-codes/">Aaj Ke Promo Codes Dekho &nearr;</a>
      </div>
    </div>
  </section>

  <section class="block">
    <h2>Promo code claim karne ke 5 steps</h2>
    <ol class="steps-list">
      <li><a href="/promo-codes/">Promo codes page</a> par jao aur apne app ka code dhoondo — har code ke saath uska app ka naam likha hota hai.</li>
      <li>Code ke paas <b>Copy</b> button dabao — code copy ho jayega, haath se type karne ki zaroorat nahi.</li>
      <li>App kholo. Agar app abhi install nahi hai to uske app page se download karo — jaise <a href="/apps/yonogames.html">Yono Games</a>, <a href="/apps/jackpots789.html">789Jackpots</a> ya <a href="/apps/slots567.html">567Slots</a>.</li>
      <li>App ke andar <b>Mail</b>, <b>Promo Code</b>, <b>Redeem</b> ya <b>Bonus</b> section kholo — har app me iska naam thoda alag ho sakta hai.</li>
      <li>Code paste karo aur <b>Claim</b> ya <b>Submit</b> dabao — bonus aapke app account me aa jayega.</li>
    </ol>
  </section>

  <section class="block">
    <h2>Code kaam nahi kar raha to kya karein?</h2>
    <div class="prose">
      <p><b>Code expire ho gaya ho sakta hai.</b> Promo codes ki validity kam hoti hai — purana code kaam nahi karta. <a href="/promo-codes/">Promo codes page</a> par naya code check karo.</p>
      <p><b>Code galat app me daala ho.</b> Har code sirf usi app me chalta hai jiske liye woh post hua tha — jaise Yono Games ka code 789Jackpots me nahi chalega.</p>
      <p><b>Code galat type hua ho.</b> Code hamesha copy-paste karo. Haath se type karne me ek letter bhi galat ho to code fail ho jata hai.</p>
      <p><b>App ka offer badal gaya ho.</b> Bonus aur offer app wale set karte hain aur kabhi bhi badal sakte hain — app ke andar sign-up ya claim ke samay dikh raha offer hi lagu hota hai.</p>
    </div>
  </section>

  <section class="block">
    <h2>Promo code kahan se lein?</h2>
    <div class="prose">
      <p>Latest codes hamesha <a href="/promo-codes/">is site ke promo codes page</a> par milte hain. Naye codes sabse pehle hamare Telegram channel <a href="{TG}" target="_blank" rel="noopener">@pcearningwala</a> par post hote hain — wahan join kar lo to code aate hi mil jayega.</p>
      <p>Popular apps ke code yahan dekho: <a href="/apps/yonogames.html">Yono Games</a> &middot; <a href="/apps/yonorummy.html">YonoRummy</a> &middot; <a href="/apps/jackpots789.html">789Jackpots</a> &middot; <a href="/apps/slots567.html">567Slots</a>.</p>
    </div>
  </section>

  <section class="block">
    <h2>Frequently asked questions</h2>
    <div class="faq">
{faq_html(faqs)}
    </div>
  </section>

  <section class="block">
    <h2>More guides</h2>
    <div class="prose">
      <p><a href="/guides/yono-games-promo-code-today.html">Yono Games Promo Code Today — aaj ke codes</a><br>
      <a href="/guides/789-jackpots-vs-567-slots.html">789Jackpots vs 567Slots — kaunsa app chunein?</a></p>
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

# ---------------------------------------------------------------- page 2: 789 vs 567
def build_789_vs_567():
    canonical = f"{DOMAIN}/guides/789-jackpots-vs-567-slots.html"
    title = "789Jackpots vs 567Slots | All Yono Games"
    desc = ("789Jackpots vs 567Slots — dono Slots apps ki tulna: sign-up bonus, min. "
            "withdrawal ₹100, download link. Dono ki details ek jagah dekho.")
    assert len(title) <= 60, len(title)
    assert len(desc) <= 160, len(desc)
    h1 = "789Jackpots vs 567Slots"
    faqs = [
        ("789Jackpots aur 567Slots ka bonus same hai?",
         "Is site ke homepage podium par dono apps ke liye ₹500 bonus listed hai. "
         "Exact offer app ke andar sign-up ke samay dikhta hai — wahi offer lagu hota hai, "
         "kyunki bonus app wale set karte hain aur badal sakte hain."),
        ("Dono apps me minimum withdrawal kitna hai?",
         "Dono me minimum withdrawal ₹100 hai — yeh dono ke app pages par listed hai. "
         "Withdrawal ke liye app ke verification steps poore karne hote hain."),
        ("Kya dono apps ek hi phone me chala sakte hain?",
         "Haan — 789Jackpots aur 567Slots alag-alag apps hain, alag download link ke "
         "saath. Dono ko ek hi phone me install karke alag account se khel sakte ho."),
    ]
    return f'''{head(title, desc, canonical, guide_jsonld(canonical, h1, faqs))}
{header()}
<main class="wrap">
  {crumbs(("Home", "/"), ("Guides", "/guides/"), (h1, None))}

  <section class="app-hero">
    <div>
      <h1>{esc(h1)}</h1>
      <p class="lede">789Jackpots aur 567Slots — dono Slots apps hain aur dono is site ke top-3 podium me hain (789Jackpots #1, 567Slots #2). Neeche dono ki tulna ek table me di hai — bonus, withdrawal aur download, sab site par listed figures se.</p>
      <p class="checked-line">Updated {CHECKED} &middot; 18+ only</p>
    </div>
  </section>

  <section class="block">
    <h2>789Jackpots vs 567Slots — ek nazar me</h2>
    <div class="spec-wrap">
      <table class="spec">
        <tr><th></th><td><b>789Jackpots</b></td><td><b>567Slots</b></td></tr>
        <tr><th>Category</th><td>Slots</td><td>Slots</td></tr>
        <tr><th>Sign-up bonus</th><td>₹500 <span class="mini-note">(homepage podium par listed)</span></td><td>₹500 <span class="mini-note">(homepage podium par listed)</span></td></tr>
        <tr><th>Minimum withdrawal</th><td>₹100</td><td>₹100</td></tr>
        <tr><th>Platform</th><td>Android (APK)</td><td>Android (APK)</td></tr>
        <tr><th>Site rank</th><td>#1 — top podium</td><td>#2 — top podium</td></tr>
        <tr><th>App page</th><td><a href="/apps/jackpots789.html">789Jackpots page &nearr;</a></td><td><a href="/apps/slots567.html">567Slots page &nearr;</a></td></tr>
      </table>
    </div>
    <p class="mini-note">Bonus figures is site ke homepage podium se liye gaye hain. Exact offer app ke andar sign-up ke samay dikhta hai — wahi lagu hota hai.</p>
  </section>

  <section class="block">
    <h2>789Jackpots kya hai?</h2>
    <div class="prose">
      <p><a href="/apps/jackpots789.html">789Jackpots</a> ek Slots app hai — reels spin karo, symbols match karo aur jackpot rounds khelo. Is site par yeh #1 podium app hai. Sign-up bonus app ke andar registration ke baad milta hai, aur minimum withdrawal ₹100 hai.</p>
    </div>
  </section>

  <section class="block">
    <h2>567Slots kya hai?</h2>
    <div class="prose">
      <p><a href="/apps/slots567.html">567Slots</a> bhi ek Slots app hai — reels, free spins aur jackpot games ke saath. Is site par yeh #2 podium app hai. Iska bhi sign-up bonus app ke andar registration ke baad milta hai, aur minimum withdrawal ₹100 hai.</p>
    </div>
  </section>

  <section class="block">
    <h2>Kaunsa app chunein?</h2>
    <div class="prose">
      <p>Site par listed figures ke hisaab se dono apps barabar hain — dono Slots hain, dono ka bonus ₹500 listed hai aur dono me minimum withdrawal ₹100 hai. Farak sirf app ka naam, uska lobby aur download link ka hai. Jo app aapko pasand aaye, uske app page se official link par download karo. Dono apps ke latest promo codes <a href="/promo-codes/">promo codes page</a> par milte hain.</p>
      <p>Dono apps 18+ ke liye hain. Real-money games me paise haarne ka khatra hota hai — koi winning ya bonus guaranteed nahi hota.</p>
    </div>
  </section>

  <section class="block">
    <h2>Frequently asked questions</h2>
    <div class="faq">
{faq_html(faqs)}
    </div>
  </section>

  <section class="block">
    <h2>More guides</h2>
    <div class="prose">
      <p><a href="/guides/how-to-claim-yono-promo-code.html">Yono promo code kaise claim karein?</a><br>
      <a href="/guides/yono-games-promo-code-today.html">Yono Games Promo Code Today — aaj ke codes</a></p>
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

# ---------------------------------------------------------------- page 3: promo code today
def build_today():
    canonical = f"{DOMAIN}/guides/yono-games-promo-code-today.html"
    title = "Yono Games Promo Code Today | All Yono Games"
    desc = ("Aaj ke Yono Games promo codes — roz naye codes promo codes page par. "
            "Code copy karo, app me paste karo. Expired aur fake codes se bacho.")
    assert len(title) <= 60, len(title)
    assert len(desc) <= 160, len(desc)
    h1 = "Yono Games Promo Code Today"
    faqs = [
        ("Aaj ke promo codes kab update hote hain?",
         "Naye codes jab hamare Telegram channel @pcearningwala par post hote hain, "
         "woh is site ke <a href=\"/promo-codes/\">promo codes page</a> par aa jate hain. "
         "Codes roz aate hain, isliye page par hamesha latest list dekho."),
        ("Code kaam nahi kar raha to kya karein?",
         "Pehle check karo code sahi app me daala hai ya nahi — har code sirf usi app "
         "me chalta hai. Phir check karo code expire to nahi hua. Naya code "
         "<a href=\"/promo-codes/\">promo codes page</a> se lo."),
        ("Kya Yono promo codes free hain?",
         "Haan — promo codes free hote hain. Koi bhi aapse code ke paise maange to mat "
         "do. Codes sirf is site ya hamare Telegram channel se lo."),
    ]
    return f'''{head(title, desc, canonical, guide_jsonld(canonical, h1, faqs))}
{header()}
<main class="wrap">
  {crumbs(("Home", "/"), ("Guides", "/guides/"), (h1, None))}

  <section class="app-hero">
    <div>
      <h1>{esc(h1)}</h1>
      <p class="lede">Aaj ke Yono Games promo codes — roz naye codes aate hain. Neeche bataya hai aaj ke codes kahan dekhein, code kaise use karein, aur fake codes se kaise bachein.</p>
      <p class="checked-line">Updated {CHECKED} &middot; 18+ only</p>
      <div class="app-cta">
        <a class="btn btn-dl" href="/promo-codes/">Aaj Ke Codes Dekho &nearr;</a>
      </div>
      <p class="mini-note"><a href="/">All Yono Games — saare 56 apps &rarr;</a></p>
    </div>
  </section>

  <section class="block">
    <h2>Aaj ke codes kahan dekhein?</h2>
    <div class="prose">
      <p>Aaj ke saare promo codes <a href="/promo-codes/">is site ke promo codes page</a> par list hote hain — har code ke saath uska app ka naam likha hota hai. Naye codes jab Telegram channel <a href="{TG}" target="_blank" rel="noopener">@pcearningwala</a> par post hote hain, woh page par aa jate hain. Isliye hamesha latest list wahi dekho — purane screenshot ya purane message ke code expire ho sakte hain.</p>
    </div>
  </section>

  <section class="block">
    <h2>Code kaise use karein?</h2>
    <ol class="steps-list">
      <li><a href="/promo-codes/">Promo codes page</a> par apne app ka aaj ka code dhoondo.</li>
      <li>Code copy karo — Copy button dabao, haath se type mat karo.</li>
      <li>App kholo aur uske andar <b>Mail</b>, <b>Promo Code</b> ya <b>Redeem</b> section me code paste karo.</li>
      <li>Claim dabao — bonus app account me aa jayega. Poora tarika yahan hai: <a href="/guides/how-to-claim-yono-promo-code.html">Yono promo code kaise claim karein</a>.</li>
    </ol>
  </section>

  <section class="block">
    <h2>Codes expire hote hain — dhyaan rakho</h2>
    <div class="prose">
      <p>Promo codes ki validity kam hoti hai. Aaj ka code kal kaam na kare to aascharya nahi — woh expire ho gaya hoga. Isliye hamesha aaj ki list se code lo, aur code milte hi use kar lo. Agar code kaam nahi kar raha to naya code check karo — purane code ko baar-baar try karne se kuch nahi hoga.</p>
    </div>
  </section>

  <section class="block">
    <h2>Fake codes se bacho</h2>
    <div class="prose">
      <p>Anjaan groups ya strangers se mile codes par bharosa mat karo — woh fake ya expire ho sakte hain. Codes sirf <a href="/promo-codes/">is site</a> ya hamare official Telegram channel <a href="{TG}" target="_blank" rel="noopener">@pcearningwala</a> se lo. Koi aapse code ke paise maange, ya code ke badle OTP / bank details maange, to woh scam hai — kabhi mat do.</p>
    </div>
  </section>

  <section class="block">
    <h2>Frequently asked questions</h2>
    <div class="faq">
{faq_html(faqs)}
    </div>
  </section>

  <section class="block">
    <h2>More guides</h2>
    <div class="prose">
      <p><a href="/guides/how-to-claim-yono-promo-code.html">Yono promo code kaise claim karein?</a><br>
      <a href="/guides/789-jackpots-vs-567-slots.html">789Jackpots vs 567Slots — kaunsa app chunein?</a></p>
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

# ---------------------------------------------------------------- write pages
GUIDES = [
    ("how-to-claim-yono-promo-code.html", build_how_to_claim),
    ("789-jackpots-vs-567-slots.html", build_789_vs_567),
    ("yono-games-promo-code-today.html", build_today),
]

os.makedirs(os.path.join(ROOT, "guides"), exist_ok=True)
for fname, fn in GUIDES:
    p = os.path.join(ROOT, "guides", fname)
    with open(p, "w", encoding="utf-8") as f:
        f.write(fn())
    print(f"wrote guides/{fname}")

print("DONE")
