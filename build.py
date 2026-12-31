#!/usr/bin/env python3
"""Builds the static support + privacy site for the A-Hackers-Guide apps into docs/.
Run: python3 build.py   (GitHub Pages serves docs/ from main)."""
import html, os, shutil, urllib.parse

REPO = "A-Hackers-Guide/apps"
SITE = "https://a-hackers-guide.github.io/apps"
PUBLISHER = "A-Hackers-Guide"
UPDATED = "December 30, 2026"

DEVICES = "iPhone, iPad, Mac, Apple TV, Apple Watch and Apple Vision Pro"
DELETE_STEPS = [
    "Delete the app from each device (this removes everything it stored on that device).",
    "If you turned on iCloud sync, also remove its iCloud data: on iPhone or iPad open Settings › [your name] › iCloud › Manage Account Storage (or Manage Storage), choose the app, and tap Delete Data. On a Mac: System Settings › [your name] › iCloud › Manage.",
]

APPS = [
  dict(slug="chess", name="Chess Coach: Puzzles & Play", short="Chess", price="Free",
    blurb="Learn chess, play friendly bots and coaches, and solve a new puzzle every day.",
    collected="none",
    stored=["Your games, puzzle progress, settings and achievements are stored on your device.",
            "If iCloud is on, progress syncs through your own iCloud account. We cannot see it."],
    sent=["<b>Game Center</b> (Apple's service), if you sign in to it, for leaderboards and achievements.",
          "<b>AI players</b> (optional, off by default): if you add your own key for an AI provider, the moves and messages of that game go directly from your device to that provider under your account. We never receive them.",
          "<b>Import games by username</b> (optional): the public username you type is sent to a public chess games service to download your finished games."],
    faq=[("Can I use the engine during live online games?", "No. Analysis is only for your own games after they're finished, never for live games on other sites."),
         ("Where did my progress go after reinstalling?", "Turn on iCloud in the app's settings on every device before deleting the app; progress then comes back when you reinstall.")]),
  dict(slug="dolphinfilter", name="DolphinFilter", short="DolphinFilter", price="Free",
    blurb="A family filter for your movies: bleeps the words you choose and covers scenes with a dolphin.",
    collected="none",
    stored=["Word lists, family profiles, filter plans (.blp files) and settings are stored on your device.",
            "Family profiles can sync through your own iCloud account. We cannot see them.",
            "Home media server addresses and sign-in tokens you enter are stored in your device's Keychain."],
    sent=["<b>Your home media server</b> (Plex, Jellyfin, Audiobookshelf or similar), only if you add one: the app talks directly to your own server.",
          "<b>The public plan library</b>: the app downloads a public list of plans from a static web page. No personal information or identifiers are sent.",
          "<b>Movie scanning</b> uses Apple's on-device speech and image recognition. Your movies are never uploaded."],
    faq=[("Does DolphinFilter work with protected streaming apps?", "It never breaks copy protection. On Apple TV it plays your own unprotected media from your home server or another DolphinFilter device."),
         ("How do I change which words are bleeped?", "Open Settings › Words. Turn each group on or off, remove a word with its ×, or type a new one into \u201cadd a word\u2026\u201d."),
         ("How do I turn on the Safari add-on on iPhone or iPad?", "Install the app, then go to Settings › Apps › Safari › Extensions (iOS 17: Settings › Safari › Extensions), turn on DolphinFilter and allow it on your streaming sites.")]),
  dict(slug="travelradio", name="TravelRadio: AM FM Road Trip", short="TravelRadio", price="Free",
    blurb="Find and play local AM, FM and HD radio wherever you drive, and plan a station lineup for your road trip.",
    collected="coarse",
    stored=["Favorites, listening history and settings are stored on your device.",
            "Favorites can sync through your own iCloud account. We cannot see them."],
    sent=["<b>Approximate location</b>: to find nearby stations, the app sends your location rounded to about 1 km (0.6 miles) to public station directories (U.S. FCC data and the open Radio Browser directory). It is not linked to you, not stored by us, and not used for tracking.",
          "<b>Radio streams</b>: when you play a station, your device connects directly to that station's stream server, like any radio app."],
    faq=[("Why doesn't a station play?", "Some stations don't offer an internet stream, or their stream is down. Try another station or an HD subchannel."),
         ("Does the app record radio?", "No. The App Store version only plays live radio.")]),
  dict(slug="company-tracker", name="Company Tracker — Business HQ", short="Company Tracker", price="Free, with Company Tracker Pro ($4.99/month)",
    blurb="Revenue, orders, subscriptions, website uptime and domain checks for independent developers and small businesses.",
    collected="none",
    stored=["Your dashboards, orders, reports and settings are stored on your device (and your own iCloud if you turn sync on).",
            "API keys you link are stored in your device's Keychain and never leave your devices except to the service they belong to."],
    sent=["<b>Services you link</b> (for example your payment or analytics provider): the app connects directly from your device using your own read-only keys.",
          "<b>Sites you monitor</b>: the app checks those sites directly, plus a public domain-registration lookup (rdap.org) and the DNS-over-HTTPS resolver you choose.",
          "<b>AI summaries</b> (optional): totals and trends (no customer names or emails) go to the AI provider whose key you added, or stay on your device with Apple's on-device AI."],
    faq=[("How often does it check for new orders?", "About every 30 minutes in the background, but iOS decides the exact timing. For a fixed schedule, add the \u201cCheck for New Orders\u201d action to a Personal Automation in the Shortcuts app."),
         ("How do I cancel Pro?", "Open Settings › [your name] › Subscriptions on your iPhone or iPad (or the App Store on Mac) and cancel Company Tracker Pro.")]),
  dict(slug="class-pet", name="Class Pet — AI Tutor", short="Class Pet", price="Starter $0.99, Plus $2/month, Premium $5/month",
    blurb="A friendly hamster tutor for every age: scan your textbook, get step-by-step help, practice, and take a morning review after a good night's sleep.",
    collected="none",
    stored=["Each learner's progress, practice history and settings are stored on your device, and in your own iCloud if you turn sync on. We cannot see it.",
            "AI account keys a grown-up links are stored in the device's Keychain, behind a parent gate."],
    sent=["<b>Cloud AI</b> (optional): only if a grown-up links their own AI account, the text of tutor questions goes directly from the device to that provider for answers. Without a linked account, tutoring uses Apple's on-device AI and nothing leaves the device.",
          "<b>Scanning</b> of textbook pages happens on the device.",
          "<b>Audiobooks and music</b>: public-domain audiobooks stream from LibriVox, and music plays from your own Apple Music if you choose it."],
    kids=True,
    faq=[("Is it safe for young children?", "Yes. There are no ads and no tracking, and purchases, settings and AI account linking sit behind a parent gate."),
         ("What is the morning review?", "A short quiz on what you studied the day before. Sleep helps memory stick, and the review shows what you remembered. The app does not teach while you sleep."),
         ("How do I cancel Plus or Premium?", "Open Settings › [your name] › Subscriptions and cancel Class Pet.")]),
  dict(slug="vault", name="Vault — Money Dashboard", short="Vault", price="Standard $4.99 one-time, Pro $4.99/month",
    blurb="A private personal finance dashboard: budgets, bills, savings goals, net worth and reports, kept on your device.",
    collected="none",
    stored=["All accounts, transactions, budgets, goals and documents are stored on your device, protected by Face ID, Touch ID or Optic ID if you turn the lock on.",
            "If you turn on iCloud sync, data is kept in your own private iCloud database. We cannot access it."],
    sent=["<b>AI summaries</b> (optional): Apple's on-device AI is the default. If you add your own AI key, a summary of totals (and merchant names only if you allow it) is sent directly to that provider under your account.",
          "<b>Market prices</b> (optional, off by default): only ticker symbols are sent to free public quote services (Stooq for stocks and funds, CoinGecko for crypto).",
          "<b>Importing your data</b>: Vault reads bank files (CSV, OFX, QFX) and PDF statements on your device. Text in scanned PDFs is recognized on your device using Apple's Vision framework. The optional Import folder lives in your own iCloud Drive or on your device.",
          "<b>Apple Pay capture</b> (optional, Pro): if you set it up, Apple's Shortcuts app passes the payment amount, merchant name and card name to Vault on your device. Vault never sees card numbers.",
          "<b>No bank logins</b>: Vault does not use bank-linking services and never asks for bank logins. None of this data is sent to us: there are no Vault servers."],
    faq=[("Does Vault give financial advice?", "No. Vault and its AI summaries explain your own numbers. They are not financial, investment or tax advice."),
         ("Can Vault move money or trade?", "No. Vault never moves money, pays bills or places trades."),
         ("How do I import my bank's transactions?", "Download a CSV, OFX or QFX file from your bank's website, then use Import in Vault and match the columns.")]),
]

CSS = """:root{--bg:#0f1220;--card:#181c2e;--fg:#eef0f7;--mut:#a7adc6;--acc:#7cc4ff;--line:#2a3050}
@media (prefers-color-scheme: light){:root{--bg:#f5f6fb;--card:#fff;--fg:#151826;--mut:#4d5470;--acc:#0a6cd6;--line:#dde1ee}}
*{box-sizing:border-box}body{margin:0;font:17px/1.6 -apple-system,BlinkMacSystemFont,"SF Pro Text",system-ui,sans-serif;background:var(--bg);color:var(--fg)}
main{max-width:760px;margin:0 auto;padding:32px 20px 64px}a{color:var(--acc)}h1{font-size:30px;line-height:1.2;margin:8px 0}
h2{font-size:21px;margin-top:32px}.mut{color:var(--mut)}.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 20px;margin:14px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}.grid .card{margin:0}
.btn{display:inline-block;background:var(--acc);color:#fff;padding:10px 16px;border-radius:12px;text-decoration:none;font-weight:600}
@media (prefers-color-scheme: dark){.btn{color:#0f1220}}nav{font-size:15px;margin-bottom:8px}li{margin:6px 0}footer{margin-top:48px;font-size:14px}"""

def page(title, body, crumbs=""):
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title>
<link rel="stylesheet" href="{crumbs}style.css"></head><body><main>{body}
<footer class="mut">{PUBLISHER} · Updated {UPDATED} · <a href="{crumbs}index.html">All apps</a></footer></main></body></html>"""

def issue_link(app):
    q = urllib.parse.urlencode({"title": f"[{app['short']}] ", "labels": app["slug"]})
    return f"https://github.com/{REPO}/issues/new?{q}"

def support(app):
    faq = "".join(f"<div class='card'><b>{html.escape(q)}</b><p>{html.escape(a)}</p></div>" for q, a in app["faq"])
    paid = "" if app["price"] == "Free" else """<div class='card'><b>I bought something but it isn't unlocked.</b><p>Open the app's settings and tap <b>Restore Purchases</b>, signed in with the same Apple Account you bought with. Purchases work on all your Apple devices. For refunds, use <a href="https://reportaproblem.apple.com">reportaproblem.apple.com</a>.</p></div>"""
    body = f"""<nav><a href="../index.html">All apps</a></nav><h1>{html.escape(app['name'])} Support</h1>
<p class="mut">{html.escape(app['blurb'])}</p><p>Available on {DEVICES}. Price: {html.escape(app['price'])}.</p>
<h2>Get help</h2><div class="card"><p>Report a problem or ask a question. We read every message and usually reply within a few days.</p>
<p><a class="btn" href="{issue_link(app)}">Contact support</a></p>
<p class="mut">This opens a public GitHub issue, so don't include passwords, keys or personal details. It needs a free GitHub account.</p></div>
<h2>Common questions</h2>{faq}{paid}
<div class='card'><b>How do I delete my data?</b><ol>{''.join(f'<li>{html.escape(s)}</li>' for s in DELETE_STEPS)}</ol></div>
<p><a href="privacy.html">Privacy Policy</a></p>"""
    return page(f"{app['short']} Support", body, "../")

def privacy(app):
    if app["collected"] == "none":
        summary = "<p><b>We don't collect any data.</b> We have no servers, no accounts, no analytics, no advertising and no tracking. We never see your information.</p>"
    else:
        summary = "<p><b>We don't collect personal data, and we don't track you.</b> We have no servers, no accounts, no analytics and no advertising. The one exception is below: an approximate location sent to public station directories, not linked to you and not kept by us.</p>"
    kids = """<h2>Children</h2><p>The app is made for every age, including children. It collects no personal information from anyone, including children under 13. There are no ads and no tracking. Only a parent or guardian can link a cloud AI account, buy a subscription or change settings, behind a parent gate. If you think a child's information was shared, contact us and we'll help.</p>""" if app.get("kids") else """<h2>Children</h2><p>The app collects no personal information from anyone, including children.</p>"""
    body = f"""<nav><a href="../index.html">All apps</a> · <a href="index.html">{html.escape(app['short'])} Support</a></nav>
<h1>{html.escape(app['name'])} Privacy Policy</h1><p class="mut">Effective {UPDATED}</p>
<div class="card">{summary}</div>
<h2>What stays on your device</h2><ul>{''.join(f'<li>{s}</li>' for s in app['stored'])}</ul>
<h2>When information leaves your device</h2><p>Only in these cases, and never to us:</p><ul>{''.join(f'<li>{s}</li>' for s in app['sent'])}</ul>
<p>Services you choose to link (such as an AI provider or your own server) handle data under their own privacy policies.</p>
<h2>Apple services</h2><p>Purchases, iCloud sync and Game Center (where used) are provided by Apple under <a href="https://www.apple.com/legal/privacy/">Apple's Privacy Policy</a>. We receive no personal information from them, only Apple's anonymous sales reports.</p>
{kids}
<h2>Deleting your data</h2><ol>{''.join(f'<li>{html.escape(s)}</li>' for s in DELETE_STEPS)}</ol>
<h2>Changes</h2><p>If this policy changes, we'll update this page and its date.</p>
<h2>Contact</h2><p><a href="{issue_link(app)}">Contact support</a> (opens a public GitHub issue; don't include personal details).</p>"""
    return page(f"{app['short']} Privacy Policy", body, "../")

def index():
    cards = "".join(f"""<div class="card"><b>{html.escape(a['name'])}</b><p class="mut">{html.escape(a['blurb'])}</p>
<a href="{a['slug']}/index.html">Support</a> · <a href="{a['slug']}/privacy.html">Privacy</a></div>""" for a in APPS)
    return page(f"{PUBLISHER} Apps", f"<h1>{PUBLISHER} Apps</h1><p class='mut'>Support and privacy for our apps on {DEVICES}.</p><div class='grid'>{cards}</div>")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs")
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    open(os.path.join(out, "style.css"), "w").write(CSS)
    open(os.path.join(out, "index.html"), "w").write(index())
    open(os.path.join(out, ".nojekyll"), "w").write("")
    for a in APPS:
        d = os.path.join(out, a["slug"]); os.makedirs(d)
        open(os.path.join(d, "index.html"), "w").write(support(a))
        open(os.path.join(d, "privacy.html"), "w").write(privacy(a))
    print("URLs:")
    for a in APPS:
        print(f"  {a['short']}: support {SITE}/{a['slug']}/  privacy {SITE}/{a['slug']}/privacy.html")
