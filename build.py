#!/usr/bin/env python3
"""Static site generator for Five Star Cleaners (FSC Cleaning & Facilities)."""
import os, html, sys
OUT = sys.argv[1]

# ---------- CONFIG: edit here, then re-run. Leave a value as None to hide it. ----------
CFG = dict(
    email="info@fivestarcleaners.uk",   # TODO confirm
    phone=None,                          # e.g. "020 0000 0000"
    cleaners=None, contracts=None, sites=None, years=None, retention=None,
    areas=None,                          # e.g. "Greater London, Kent, Essex"
    site_url="https://fivestarcleaners.uk",
)
TP_URL = "https://uk.trustpilot.com/review/fivestarcleaners.uk"

def esc(s): return html.escape(s, quote=True)

NAV = [("Home", "/"), ("Residential Cleaning", "/residential-cleaning"), ("Commercial Cleaning", "/commercial-cleaning"),
       ("Sectors", "/sectors"), ("Case Studies", "/case-studies"), ("About Us", "/about-us"),
       ("Quality &amp; Compliance", "/quality-compliance"), ("Contact", "/contact")]

SERVICES = {
 "contract-cleaning": dict(t="Contract cleaning", d="Keep your premises clean and presentable with a regular cleaning schedule built around your business.", cta="Explore contract cleaning", img="fleet",
   intro="A regular, reliable cleaning service planned around your premises, people and operating hours. We agree a written specification and service standards with you, then deliver them consistently.",
   inc=["Daily, weekly or custom-frequency cleaning schedules","Washrooms, kitchens and welfare areas","Floors, surfaces and high-touch point sanitising","Waste removal and consumables restocking","Periodic tasks planned into one service plan","Early-morning, evening or out-of-hours options (subject to availability)"],
   ben=["One service plan instead of several suppliers","A named contact for queries and changes","Agreed service checks and performance measures"]),
 "office-cleaning": dict(t="Office cleaning", d="Create a welcoming workplace for staff, clients and visitors.", cta="Explore office cleaning", img="supervisor",
   intro="A clean, well-presented office supports wellbeing, productivity and the impression you make on clients. We tailor cleaning to how your workspace is actually used.",
   inc=["Desks, meeting rooms and reception areas","Kitchenettes, breakout areas and washrooms","Carpet and hard-floor care","Glass, partitions and internal windows","High-touch point sanitising","Flexible out-of-hours cleaning"],
   ben=["Minimal disruption to your team","Consistent presentation for visitors","Scalable as your premises change"]),
 "deep-cleaning": dict(t="Deep cleaning", d="Refresh high-use areas with planned, thorough cleaning.", cta="Discuss a deep clean", img="van",
   intro="Planned, thorough cleaning that goes beyond the daily routine, ideal for holiday periods, seasonal resets or after a busy period of use.",
   inc=["Machine scrubbing and floor restoration","Carpet and upholstery cleaning","Detailed washroom and kitchen descale and sanitise","High-level and hard-to-reach dusting","Wall, door and fixture cleaning","One-off or scheduled periodic programmes"],
   ben=["Planned around closures and holidays","Restores worn or heavily used areas","Can be combined with a regular contract"]),
 "property-cleaning": dict(t="Property cleaning", d="Prepare properties for their next occupants with cleaning tailored to handover requirements.", cta="Request a quote", img="fleet",
   intro="For landlords, agents and property managers: end-of-tenancy, handover and communal-area cleaning to the standard your next occupants expect.",
   inc=["End-of-tenancy and handover cleans","Communal areas, stairwells and entrances","Post-refurbishment and builders cleans","Probate and clearance cleans","Void property preparation","Checklist-based completion"],
   ben=["Quick turnaround between occupants","Consistent standards across a portfolio","Clear, itemised scope"]),
}

SERVICES["contract-cleaning"].update(img="fleet",ox="12% 40%",z=1.15)
SERVICES["office-cleaning"].update(img="supervisor",ox="60% 40%",z=1.0)
SERVICES["deep-cleaning"].update(img="fleet",ox="68% 86%",z=1.9)
SERVICES["property-cleaning"].update(img="van",ox="40% 40%",z=1.0)

SECTORS = {
 "education": dict(t="Education", tag="Supporting spaces where children learn", d="Cleaning designed around the school day, with attention to hygiene, safeguarding and high-touch areas.", cta="Discover education cleaning", img="supervisor",
   body="Schools, nurseries and colleges need cleaning that works around the timetable, protects pupils and keeps hygiene standards consistently high. We plan service around term time, holidays and site-specific safeguarding requirements.",
   pts=["Cleaning scheduled around the school day and term dates","Enhanced attention to washrooms, Early Years areas and high-touch points","Safeguarding-aware working: appropriate DBS checks where required and eligible","Holiday deep cleaning programmes","Colour-coded equipment to reduce cross-contamination","A named contact for the school business manager"], target=True),
 "offices": dict(t="Offices", tag="Making workplaces ready for business", d="Help your teams work in a clean and welcoming environment.", cta="Discover workplace cleaning", img="team-meeting",
   body="From small offices to multi-floor workplaces, we deliver cleaning that keeps teams comfortable and clients impressed, scheduled around your working patterns.",
   pts=["Daily or periodic office cleaning","Meeting rooms, reception and breakout areas","Kitchens and washrooms","Out-of-hours and early-morning options","Consumables supply and restocking","Periodic deep cleans"]),
 "community-and-faith": dict(t="Community and faith", tag="Caring for shared spaces", d="Keep facilities welcoming for congregations, community groups and visitors.", cta="Discover community cleaning", img="van",
   body="Places of worship, community halls and charity premises are used by many people and often at unusual times. We work around services, events and bookings to keep shared spaces clean and welcoming.",
   pts=["Cleaning around services, events and hire bookings","Halls, worship spaces, kitchens and washrooms","Respectful, site-sensitive working","Pre- and post-event cleans","Flexible schedules for volunteer-run organisations","Periodic deep cleaning"]),
 "property": dict(t="Property", tag="Preparing spaces for their next chapter", d="Support landlords and property managers with communal-area and handover cleaning.", cta="Discover property cleaning", img="fleet",
   body="Landlords, letting agents and property managers rely on us for dependable communal-area cleaning and fast, thorough handover cleans between occupants.",
   pts=["Communal-area cleaning schedules","End-of-tenancy and handover cleans","Void property preparation","Post-refurbishment cleans","Portfolio-wide consistency","Clear, itemised pricing"]),
 "retail": dict(t="Retail", tag="Presentation that supports your brand", d="General overview of cleaning support for shops, showrooms and retail units.", cta="Discuss retail cleaning", img="fleet", other=True,
   body="Retail premises need to look their best for customers every day. Here is an overview of the cleaning support we can plan for retail environments.",
   pts=["Pre-opening and after-hours cleaning","Shop floors, fitting rooms and customer washrooms","Glass, entrances and display areas","Periodic floor scrubbing and deep cleans","Waste and consumables management"]),
 "healthcare": dict(t="Healthcare", tag="Hygiene-focused cleaning support", d="General overview of cleaning support for clinics, surgeries and care-related settings.", cta="Discuss healthcare cleaning", img="supervisor", other=True,
   body="Healthcare-related premises have strict hygiene expectations. Here is an overview of what we can plan with you, subject to a site survey and your own infection-control requirements.",
   pts=["Site-specific specifications agreed in advance","Colour-coded equipment and clear task separation","Attention to high-touch points and washrooms","Safe handling of products under COSHH","Vetting and induction arrangements agreed per site"]),
 "public-buildings": dict(t="Public buildings", tag="Dependable cleaning for shared civic spaces", d="General overview of cleaning support for libraries, offices, leisure and civic buildings.", cta="Discuss public building cleaning", img="team-meeting", other=True,
   body="Public buildings serve many people each day. Here is an overview of the contract cleaning we can plan, with clear specifications and reporting suited to public-sector procurement.",
   pts=["Written specifications and agreed service standards","Clear reporting and performance measures","Risk assessments and method statements for relevant tasks","Flexible hours around public opening times","Named contact and escalation route"]),
}

WHY = [("Compliant and safe","We agree cleaning specifications and safe working arrangements for your premises, with appropriate risk assessments and safe product handling.","M12 2l8 4v6c0 5-3.5 8.5-8 10-4.5-1.5-8-5-8-10V6z"),
 ("People you can trust","Our recruitment, induction and supervision processes help ensure the right people are working on your premises. We arrange appropriate DBS checks where required and eligible.","M16 11a4 4 0 10-8 0 4 4 0 008 0zM4 21c0-4 3.6-7 8-7s8 3 8 7"),
 ("Save time and simplify cleaning","Bring regular and periodic cleaning together under one service plan, reducing the time spent coordinating different suppliers.","M12 6v6l4 2M12 2a10 10 0 100 20 10 10 0 000-20z"),
 ("Local, responsive service","A named contact helps you raise queries, discuss changes and resolve issues quickly.","M12 22s7-6.5 7-12a7 7 0 10-14 0c0 5.5 7 12 7 12zM12 12a2.5 2.5 0 100-5 2.5 2.5 0 000 5z"),
 ("Flexible cleaning","We plan cleaning around your operating hours, with early-morning, evening and periodic cleaning options subject to availability.","M3 12a9 9 0 0115-6.7L21 8M21 3v5h-5M21 12a9 9 0 01-15 6.7L3 16M3 21v-5h5"),
 ("Clear reporting","We agree service checks and performance measures with you, so you know how your cleaning service is performing.","M4 20V10M10 20V4M16 20v-7M22 20H2"),
 ("Responsible cleaning","We aim to reduce unnecessary product use and waste through appropriate product selection, dosing and staff training.","M5 21c0-9 5-15 15-16 0 10-6 15-15 16zM5 21c2-5 5-8 9-10"),
 ("Fully insured","We can provide details of our relevant insurance cover during contract discussions.","M9 12l2 2 4-4M12 2l8 4v6c0 5-3.5 8.5-8 10-4.5-1.5-8-5-8-10V6z")]

# Genuine Trustpilot reviews (uk.trustpilot.com/review/fivestarcleaners.uk). Short verbatim quotes only.
REVIEWS = [("Fahimeh","Oct 2026","Absolutely brilliant service","Nithin and Shibin did an outstanding job cleaning the property yesterday."),
 ("Diana","Jul 2026","Very thorough and excellent service","Very thorough and excellent service. Certainly recommend."),
 ("Frances Ross","Apr 2026","Efficient prompt polite cleaners","Turned our new flat from a nightmare dirty space including balcony to a sparkling clean home."),
 ("Carol Fullbrook","Feb 2026","They did a probate clean for us – excellent job","The cleaners did work extremely hard and did an excellent job."),
 ("Max","Oct 2025","Moving in clean","Amal, Ayush and Nithin were thorough, arrived on time and did a great job!"),
 ("Daniel","Oct 2024","Professional; Quality; Value","Always professional, quality work, and good value.")]

def stars(n=5): return '<span class="stars" aria-label="%d out of 5 stars">%s</span>' % (n, "★"*n)

def header(active):
    links = "".join('<a href="%s"%s>%s</a>' % (h, ' class="active" aria-current="page"' if h == active else "", t) for t, h in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap"><span>Commercial &amp; public sector cleaning · Residential bookings</span><span><a href="{TP_URL}" target="_blank" rel="noopener">★ 4.0 on Trustpilot</a> &nbsp;·&nbsp; <a href="mailto:{CFG["email"]}">{CFG["email"]}</a></span></div></div>
<header class="site-header"><div class="wrap bar">
<a class="logo" href="/" aria-label="FSC Cleaning &amp; Facilities – home"><img src="/assets/img/01_FSC_Primary_Navy_Gold.svg" alt="FSC Cleaning &amp; Facilities" width="120" height="87"></a>
<button class="menu-btn" aria-expanded="false" aria-controls="nav" aria-label="Menu"><span></span><span></span><span></span></button>
<nav id="nav" aria-label="Main">{links}<a class="btn btn-gold nav-cta" href="/contact?type=quote">Request a quote</a></nav>
</div></header>'''

def footer():
    ph = f'<li>Tel: <a href="tel:{CFG["phone"].replace(" ","")}">{CFG["phone"]}</a></li>' if CFG["phone"] else ""
    return f'''<footer class="site-footer"><div class="wrap grid4">
<div><img src="/assets/img/02_FSC_Dark_Background_White_Gold.svg" alt="FSC Cleaning &amp; Facilities" width="140" height="101" loading="lazy">
<p>Cleaner spaces. Safer environments. Reliable service.</p></div>
<div><h3>Services</h3><ul>{"".join(f'<li><a href="/services/{k}">{v["t"]}</a></li>' for k,v in SERVICES.items())}<li><a href="/residential-cleaning">Residential cleaning</a></li></ul></div>
<div><h3>Sectors</h3><ul>{"".join(f'<li><a href="/sectors/{k}">{v["t"]}</a></li>' for k,v in SECTORS.items())}</ul></div>
<div><h3>Company</h3><ul><li><a href="/about-us">About us</a></li><li><a href="/case-studies">Case studies</a></li><li><a href="/quality-compliance">Quality &amp; compliance</a></li><li><a href="/contact">Contact</a></li>{ph}<li><a href="mailto:{CFG["email"]}">{CFG["email"]}</a></li></ul></div>
</div><div class="wrap legal"><span>© 2026 FSC Cleaning &amp; Facilities (Five Star Cleaners). All rights reserved.</span><a href="{TP_URL}" rel="noopener" target="_blank">Reviews on Trustpilot</a></div></footer>'''

def page(path, title, desc, body, active=None, hero_img=None):
    full = f'''<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | Five Star Cleaners</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{CFG["site_url"]}{path if path!="/" else ""}">
<meta property="og:title" content="{esc(title)} | Five Star Cleaners"><meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="{CFG["site_url"]}/assets/img/fleet.jpg">
<link rel="icon" href="/favicon.ico"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><meta name="theme-color" content="#002346">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600&family=Hanken+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet"><link rel="stylesheet" href="/assets/style.css"></head><body>
{header(active or path)}
<main id="main">{body}</main>
{footer()}
<script src="/assets/site.js" defer></script></body></html>'''
    fp = os.path.join(OUT, path.strip("/"), "index.html") if path != "/" else os.path.join(OUT, "index.html")
    # flat files for cleanUrls: /about-us -> about-us.html (avoids trailing-slash redirects)
    if path != "/":
        fp = os.path.join(OUT, path.strip("/") + ".html")
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w").write(full)

def phero(h1, lead, img, crumbs="", ctas=""):
    return f'''<section class="page-hero has-img"><img class="bg" src="/assets/img/{img}.jpg" alt="" width="1400" height="700"><div class="wrap"><p class="crumbs">{crumbs}</p><h1>{h1}</h1><p class="lead">{lead}</p><div class="cta-row">{ctas}</div></div></section>'''

def cta_band(h="Ready to discuss your premises?", p="Tell us about your site and we will come back with a clear proposal. We can also arrange a site survey.", residential=True):
    r = '<a class="btn btn-ghost-light" href="/residential-cleaning">Book residential cleaning</a>' if residential else ""
    return f'''<section class="band"><div class="wrap center"><h2>{h}</h2><p>{p}</p><div class="cta-row c"><a class="btn btn-gold" href="/contact?type=quote">Request a quote</a><a class="btn btn-ghost-light" href="/contact?type=survey">Arrange a site survey</a>{r}</div></div></section>'''

def svc_rows():
    return '<div class="svc-grid">' + "".join(f'<a class="svc-card" href="/services/{k}"><div class="ph"><img src="/assets/img/{v["img"]}.jpg" alt="" loading="lazy" style="object-position:{v["ox"]};transform-origin:{v["ox"]};--z:{v["z"]}"><span class="num">{i:02d}</span></div><div class="bd"><h3>{v["t"]}</h3><p>{v["d"]}</p><span class="go">{v["cta"]} <i>→</i></span></div></a>' for i,(k,v) in enumerate(SERVICES.items(),1)) + '</div>'

def sector_cols(items):
    return '<div class="cols">' + "".join(f'<a class="col" href="/sectors/{k}"><span class="num">{i:02d}</span><h3>{v["t"]}</h3><p class="tag">{v["tag"]}</p><p>{v["d"]}</p><span class="go">{v["cta"]} <i>→</i></span></a>' for i,(k,v) in enumerate(items,1)) + '</div>'

def whygrid(items=WHY):
    return '<div class="why2">' + "".join(f'<article><span class="ghost">{i:02d}</span><span class="ic"><svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{ic}"/></svg></span><h3>{t}</h3><p>{d}</p></article>' for i,(t,d,ic) in enumerate(items,1)) + "</div>"

def _old_whygrid(items=WHY):
    return '<div class="cards c4">' + "".join(f'<article class="card why"><svg viewBox="0 0 24 24" width="34" height="34" fill="none" stroke="#CC8E03" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{ic}"/></svg><h3>{t}</h3><p>{d}</p></article>' for t, d, ic in items) + "</div>"

def stats():
    items = []
    for k, label in [("cleaners","Cleaners"),("contracts","Active commercial contracts"),("sites","Sites cleaned"),("years","Years in business"),("retention","Customer retention")]:
        if CFG[k]: items.append((CFG[k], label))
    if CFG["areas"]: items.append((CFG["areas"], "Areas served"))
    items.append(("4.0 / 5", "Trustpilot TrustScore (21 reviews)"))
    items.append(("5★", "Rated by 81% of reviewers"))
    return '<div class="stats">' + "".join(f'<div><strong>{v}</strong><span>{l}</span></div>' for v, l in items) + "</div>"

def review_cards(rs=REVIEWS):
    cards="".join(f'<figure class="rcard">{stars()}<blockquote>{esc(q)}</blockquote><figcaption><span class="av">{esc(n[0])}</span><span><strong>{esc(n)}</strong><small>{d} · {esc(t)}</small></span></figcaption></figure>' for n,d,t,q in rs)
    return f'<div class="rev-wrap"><div class="rev-score"><strong>4.0</strong>{stars()}<span>“Great” · 21 reviews on Trustpilot</span><a class="go" href="{TP_URL}" target="_blank" rel="noopener">Read all reviews <i>→</i></a></div><div class="rev-grid">{cards}</div></div>'
def _old_review_cards(rs=REVIEWS):
    return '<div class="cards c3">' + "".join(f'<figure class="card review">{stars()}<blockquote>“{esc(q)}”</blockquote><figcaption><strong>{esc(n)}</strong> · {d}<br><small>{esc(t)}</small></figcaption></figure>' for n, d, t, q in rs) + "</div>" + f'<p class="center small">Genuine customer reviews from <a href="{TP_URL}" target="_blank" rel="noopener">Trustpilot</a>. Rated 4.0 “Great” from 21 reviews.</p>'

def creds():
    return f'''<div class="creds"><div class="cred"><img src="/assets/img/safecontractor.png" alt="SafeContractor" width="415" height="75" loading="lazy"><span>SafeContractor</span></div>
<div class="cred"><strong>COSHH</strong><span>Safe use, dilution and storage of products</span></div>
<div class="cred"><strong>DBS</strong><span>Checks arranged where required and eligible</span></div>
<div class="cred"><strong>Insured</strong><span>Details provided during contract discussions</span></div></div>'''

# ---------------- pages ----------------
# HOME
home = f'''<section class="hero"><img class="bg" src="/assets/img/fleet.jpg" alt="FSC branded electric cleaning vans and equipment outside a modern office building" width="1600" height="900" fetchpriority="high"><div class="wrap"><div class="hero-copy">
<p class="eyebrow">Commercial &amp; public sector cleaning</p>
<h1>Cleaner spaces.<br>Safer environments.<br><em>Reliable service.</em></h1>
<p class="lead">Five Star Cleaners provides cleaning solutions tailored to your premises, people and operating hours. We work with you to agree the right cleaning schedule and service standards for your business.</p>
<div class="cta-row"><a class="btn btn-gold" href="/contact?type=quote">Request a quote</a><a class="btn btn-ghost-light" href="/contact?type=survey">Arrange a site survey</a></div>
<p class="hero-links"><a href="#services">Explore our services</a><a href="/contact">Speak to our team</a><a href="/residential-cleaning">Book residential cleaning</a></p></div></div></section>
<section class="strip"><div class="wrap strip-in"><img src="/assets/img/safecontractor.png" alt="SafeContractor" width="150" height="27"><span>COSHH-aware working</span><span>DBS checks where required &amp; eligible</span><span>Trustpilot 4.0 · “Great”</span><span>Named contact for every site</span></div></section>
<section id="services" class="sec"><div class="wrap"><p class="kicker">Services</p><h2>Explore our exceptional services</h2><p class="lead2">Discover cleaning solutions for your premises, from regular contract cleaning to planned deep cleaning.</p>
{svc_rows()}</div></section>
<section class="sec dark"><div class="wrap"><p class="kicker">Sectors</p><h2>Sectors we support</h2><p class="lead2">Cleaning planned around the way each type of building is actually used.</p>
{sector_cols(list(SECTORS.items())[:4])}
<p class="center"><a class="btn btn-gold" href="/sectors">View all sectors, including retail, healthcare and public buildings</a></p></div></section>
<section class="sec alt"><div class="wrap"><p class="kicker">At a glance</p><h2>The scale of our service</h2><p class="lead2">Trusted by customers and recognised for safe working.</p>{stats()}{creds()}</div></section>
<section class="sec alt"><div class="wrap"><p class="kicker">Why us</p><h2>Why choose Five Star Cleaners?</h2>{whygrid()}</div></section>
<section class="sec"><div class="wrap split"><img class="rounded" src="/assets/img/team-meeting.jpg" alt="An FSC team member meeting a client" loading="lazy" width="700" height="466"><div><p class="kicker">Compliance</p><h2>A compliance-first approach</h2><p>We work with customers to understand their site requirements and agree safe working arrangements before cleaning begins.</p><ul class="ticks"><li><strong>COSHH</strong> – safe use, dilution and storage of cleaning products, supported by risk assessments and staff training.</li><li><strong>RAMS</strong> – suitable risk assessments and method statements for relevant tasks and sites.</li><li><strong>Health and safety</strong> – working practices aligned with relevant UK health and safety duties and HSE guidance.</li><li><strong>Sensitive environments</strong> – site-specific safeguarding, access, vetting and hygiene arrangements.</li></ul><a class="btn btn-navy" href="/quality-compliance">Quality &amp; compliance</a></div></div></section>
<section class="sec alt"><div class="wrap"><p class="kicker">Reviews</p><h2>What our customers say</h2>{review_cards(REVIEWS[:3])}</div></section>
<section class="sec"><div class="wrap split rev"><div><h2>Looking for a home clean?</h2><p>We also provide trusted residential cleaning, including regular cleans, deep cleans, end-of-tenancy and move-in cleans.</p><a class="btn btn-gold" href="/residential-cleaning">Book residential cleaning</a></div><img class="rounded" src="/assets/img/van.jpg" alt="FSC branded cleaning van" loading="lazy" width="500" height="666" style="max-height:380px;object-fit:cover"></div></section>
{cta_band()}'''
page("/", "Commercial & Residential Cleaning Services", "Five Star Cleaners provides cleaning solutions tailored to your premises, people and operating hours: contract, office, deep and property cleaning.", home)

# RESIDENTIAL
res_svcs = [("Regular home cleaning","Weekly or fortnightly cleans to keep your home fresh."),("Deep cleaning","A thorough top-to-bottom clean, ideal for a seasonal reset."),("End of tenancy","Handover cleaning to help meet inventory and agent requirements."),("Move-in cleaning","Start in a clean, fresh home before the boxes arrive."),("Probate and clearance cleans","Careful, thorough cleaning of properties after bereavement or clearance."),("Post-build and refurbishment","Remove dust and debris after builders have finished.")]
res = phero("Residential cleaning you can rely on", "Friendly, thorough home cleaning from a team our customers rate “Great” on Trustpilot. Cleaners bring their own products and equipment.", "van", '<a href="/">Home</a> / Residential', '<a class="btn btn-gold" href="#book">Book residential cleaning</a><a class="btn btn-ghost-light" href="'+TP_URL+'" target="_blank" rel="noopener">Read our reviews</a>') + f'''
<section class="sec"><div class="wrap"><h2>Our residential services</h2><div class="cards c3">{"".join(f'<article class="card"><h3>{t}</h3><p>{d}</p></article>' for t,d in res_svcs)}</div></div></section>
<section class="sec alt"><div class="wrap"><h2>What residential customers say</h2>{review_cards()}</div></section>
<section id="book" class="sec"><div class="wrap narrow"><h2>Book residential cleaning</h2><p class="lead2">Tell us about your home and we will confirm availability and a price.</p>
<form class="form" data-subject="Residential cleaning booking"><input type="hidden" name="Enquiry type" value="Residential booking">
<div class="row"><label>Full name<input name="Name" required autocomplete="name"></label><label>Phone<input name="Phone" type="tel" required autocomplete="tel"></label></div>
<div class="row"><label>Email<input name="Email" type="email" required autocomplete="email"></label><label>Postcode<input name="Postcode" required autocomplete="postal-code"></label></div>
<div class="row"><label>Service<select name="Service"><option>Regular home cleaning</option><option>Deep cleaning</option><option>End of tenancy</option><option>Move-in cleaning</option><option>Probate / clearance clean</option><option>Post-build clean</option></select></label><label>Preferred date<input name="Preferred date" type="date"></label></div>
<div class="row"><label>Bedrooms<select name="Bedrooms"><option>Studio</option><option>1</option><option>2</option><option selected>3</option><option>4</option><option>5+</option></select></label><label>Bathrooms<select name="Bathrooms"><option>1</option><option>2</option><option>3+</option></select></label></div>
<label>Anything else we should know?<textarea name="Notes" rows="4"></textarea></label><button class="btn btn-gold" type="submit">Send booking request</button><p class="small form-note">This opens your email app with your details ready to send.</p></form></div></section>'''
page("/residential-cleaning", "Residential Cleaning", "Book trusted residential cleaning: regular, deep, end-of-tenancy, move-in and probate cleans. Rated Great on Trustpilot.", res)

# COMMERCIAL
com = phero("Commercial cleaning, built around your business", "Contract, office, deep and property cleaning with agreed specifications, a named contact and clear reporting.", "fleet", '<a href="/">Home</a> / Commercial', '<a class="btn btn-gold" href="/contact?type=quote">Request a quote</a><a class="btn btn-ghost-light" href="/contact?type=survey">Arrange a site survey</a>') + f'''
<section class="sec"><div class="wrap"><h2>Our services</h2>{svc_rows()}</div></section>
<section class="sec alt"><div class="wrap"><h2>How we work with you</h2><ol class="steps"><li><strong>Site survey</strong>We visit, understand your premises, people and hours.</li><li><strong>Specification</strong>We agree a written scope, frequencies and service standards.</li><li><strong>Mobilisation</strong>Risk assessments, inductions and a named contact in place.</li><li><strong>Service &amp; review</strong>Agreed service checks and performance measures, reviewed with you.</li></ol></div></section>
<section class="sec"><div class="wrap"><p class="kicker">Why us</p><h2>Why choose Five Star Cleaners?</h2>{whygrid()}</div></section>
<section class="sec alt"><div class="wrap"><h2>Sectors we support</h2><div class="chips">{"".join(f'<a href="/sectors/{k}">{v["t"]}</a>' for k,v in SECTORS.items())}</div></div></section>{cta_band(residential=False)}'''
page("/commercial-cleaning", "Commercial Cleaning", "Commercial cleaning tailored to your premises, people and operating hours: contract, office, deep and property cleaning.", com)

# SERVICE PAGES
for k, v in SERVICES.items():
    others = "".join(f'<a href="/services/{a}">{b["t"]}</a>' for a, b in SERVICES.items() if a != k)
    b = phero(v["t"], v["d"], v["img"], f'<a href="/">Home</a> / <a href="/commercial-cleaning">Commercial</a> / {v["t"]}', f'<a class="btn btn-gold" href="/contact?type=quote&amp;service={k}">{v["cta"]}</a>') + f'''
<section class="sec"><div class="wrap two"><div><h2>About this service</h2><p>{v["intro"]}</p><h3>What can be included</h3><ul class="ticks">{"".join(f"<li>{i}</li>" for i in v["inc"])}</ul></div>
<aside class="panel"><h3>Benefits</h3><ul class="ticks">{"".join(f"<li>{i}</li>" for i in v["ben"])}</ul><h3>How to enquire</h3><p>Request a quote or arrange a site survey. We will agree scope, frequency and standards with you.</p><a class="btn btn-gold" href="/contact?type=quote&amp;service={k}">{v["cta"]}</a></aside></div></section>
<section class="sec alt"><div class="wrap"><h2>Other services</h2><div class="chips">{others}</div></div></section>{cta_band()}'''
    page(f"/services/{k}", v["t"], v["d"], b, active="/commercial-cleaning")

# SECTORS
sec_cards = sector_cols
items = list(SECTORS.items())
sp = phero("Sectors we support", "Cleaning designed around how each building is used, with service standards agreed with you.", "team-meeting", '<a href="/">Home</a> / Sectors') + f'''
<section class="sec dark"><div class="wrap"><h2>Our core sectors</h2>{sec_cards(items[:4])}</div></section>
<section class="sec alt"><div class="wrap"><h2>Other sectors: how we can help</h2><p class="lead2">General overviews of the support we can plan for these sectors.</p>{sec_cards(items[4:])}</div></section>{cta_band()}'''
page("/sectors", "Sectors", "Cleaning for education, offices, community and faith, property, retail, healthcare and public buildings.", sp)

for k, v in SECTORS.items():
    note = '<p class="notice">This is a general overview of the support we can plan for this sector. Please <a href="/contact">contact us</a> to discuss your requirements.</p>' if v.get("other") else ""
    edu = '<p class="notice">We tailor cleaning to the school day and agree safeguarding and vetting arrangements with each school before work begins.</p>' if v.get("target") else ""
    b = phero(v["t"], v["tag"] + ". " + v["d"], v["img"], f'<a href="/">Home</a> / <a href="/sectors">Sectors</a> / {v["t"]}', f'<a class="btn btn-gold" href="/contact?type=quote&amp;sector={k}">{v["cta"]}</a>') + f'''
<section class="sec"><div class="wrap two"><div><h2>{v["t"]} cleaning</h2><p>{v["body"]}</p>{note}{edu}<h3>What we can plan for you</h3><ul class="ticks">{"".join(f"<li>{i}</li>" for i in v["pts"])}</ul></div>
<aside class="panel"><h3>How to enquire</h3><p>Request a quote or arrange a site survey. We will agree the right schedule and standards for your premises.</p><a class="btn btn-gold" href="/contact?type=quote&amp;sector={k}">{v["cta"]}</a><a class="btn btn-navy" href="/contact?type=survey">Arrange a site survey</a></aside></div></section>
<section class="sec alt"><div class="wrap"><p class="kicker">Why us</p><h2>Why choose Five Star Cleaners?</h2>{whygrid(WHY[:4])}</div></section>{cta_band()}'''
    page(f"/sectors/{k}", v["t"] + " cleaning", v["d"], b, active="/sectors")

# CASE STUDIES
cs = phero("Case studies", "Examples of the standard of evidence and reporting we aim to provide for every contract.", "supervisor", '<a href="/">Home</a> / Case studies') + f'''
<section class="sec"><div class="wrap narrow"><div class="notice big"><strong>Illustrative case study for guidance purposes only.</strong> All contract details and performance metrics below are fictional and show the standard of evidence and detail we aim to capture in genuine case studies. Genuine case studies will be added as customer approvals are confirmed.</div>
<h2>Primary school contract cleaning services</h2>
<dl class="facts"><div><dt>Client</dt><dd>Oakwood Primary School, South East London (illustrative)</dd></div><div><dt>Sector</dt><dd>Education</dd></div><div><dt>Annual contract value</dt><dd>£56,000</dd></div><div><dt>Initial duration</dt><dd>Three years, extended by two years</dd></div><div><dt>Total contract value</dt><dd>£280,000</dd></div><div><dt>School population</dt><dd>484 pupils</dd></div><div><dt>Cleaning area</dt><dd>2,270m²</dd></div><div><dt>Workforce</dt><dd>Six operatives incl. a working supervisor</dd></div></dl>
<h3>Client requirements</h3><p>Comprehensive cleaning across a two-form entry primary school, including its Early Years provision: daily term-time cleaning across 39 weeks and 20 days of specialist deep cleaning during school holidays. Priorities: consistently high hygiene standards, safeguarding pupils, minimising disruption to learning, improving environmental performance and value for money.</p>
<h3>Our approach</h3><p>A site-specific specification covering classrooms, washrooms, corridors, offices, communal areas and specialist learning spaces, with enhanced frequencies in high-risk areas such as the Early Years Unit. A dedicated Contract Manager and working Site Supervisor provided a single point of contact. All six operatives completed appropriate DBS checks, safeguarding training, COSHH awareness and site-specific inductions before starting, and cleaning was scheduled around the school timetable.</p>
<h3>Service improvements and innovation</h3><ul class="ticks"><li><strong>Digital attendance monitoring</strong> – electronic clocking in and out, enabling prompt replacement cover.</li><li><strong>Quality assurance</strong> – daily supervisor inspections and monthly management audits.</li><li><strong>Colour-coded cleaning</strong> – equipment allocated to designated areas to minimise cross-contamination.</li><li><strong>Customer reporting</strong> – monthly reports on attendance, audits, complaints, corrective actions and improvements.</li><li><strong>Environmental improvements</strong> – concentrated products, controlled dosing and reusable microfibre equipment.</li></ul><p>Quarterly service improvement meetings with the School Business Manager reviewed performance and upcoming school activities.</p>
<h3>Performance and measurable outcomes</h3><p>Throughout the initial three-year contract, performance met or exceeded every agreed target.</p>
<div class="perf">
<div class="perf-top">
<div class="meter"><span class="lbl">Cleaning quality audit score</span><strong>98.2%</strong><div class="track"><i class="fill" style="--w:98.2%"></i><b class="tgt" style="left:95%"></b></div><span class="cap">Average score · contractual target 95%</span></div>
<div class="meter"><span class="lbl">Scheduled shifts covered</span><strong>99.6%</strong><div class="track"><i class="fill" style="--w:99.6%"></i><b class="tgt" style="left:98%"></b></div><span class="cap">Of all scheduled shifts · target 98%</span></div>
</div>
<div class="perf-grid">
<div><strong>100%</strong><span>Mandatory training &amp; safeguarding compliance</span></div>
<div><strong>98%</strong><span>Customer satisfaction rating</span></div>
<div><strong>100%</strong><span>Complaints resolved within 24 hours</span></div>
<div><strong>60<small>/60</small></strong><span>Holiday deep-clean days completed</span></div>
<div><strong>Zero</strong><span>Recorded safeguarding breaches</span></div>
</div>
<div class="perf-env"><span class="lbl">Environmental improvement vs initial baseline</span>
<div class="env"><strong><em>↓</em>22%</strong><span>Chemical consumption</span></div>
<div class="env"><strong><em>↓</em>14%</strong><span>Cleaning-related water use</span></div></div>
</div>
<h3>Contract retention and added value</h3><p>After the initial three-year term, the school exercised both annual extension options, retaining Five Star Cleaners for a further two years, reflecting sustained performance, communication, workforce continuity and continuous improvement. Added value included complimentary annual carpet spot treatments, enhanced cleaning after school events and flexible scheduling during special activities.</p>
<h3>Client benefits</h3><p>A consistently clean and safe learning environment, reduced administrative burden, improved visibility of contractor performance and measurable environmental improvements.</p>
<figure class="quote"><blockquote>“Five Star Cleaners consistently delivers high cleaning standards, excellent communication and a reliable service. Their proactive approach and commitment to quality made extending their contract an easy decision.”</blockquote><figcaption>School Business Manager, Oakwood Primary School <em>(illustrative)</em></figcaption></figure>
<p><a class="btn btn-gold" href="/contact?type=quote">Discuss a similar requirement</a></p></div></section>
<section class="sec alt"><div class="wrap"><h2>Verified customer reviews</h2>{review_cards()}</div></section>{cta_band()}'''
page("/case-studies", "Case Studies", "Illustrative case study and customer reviews showing the standard of service and reporting Five Star Cleaners aims to deliver.", cs)

# ABOUT
about = phero("About Five Star Cleaners", "FSC Cleaning &amp; Facilities provides commercial and residential cleaning with a focus on reliability, safety and clear communication.", "team-meeting", '<a href="/">Home</a> / About us') + f'''
<section class="sec"><div class="wrap two"><div><h2>Who we are</h2><p>Five Star Cleaners (FSC Cleaning &amp; Facilities) delivers cleaning for businesses, public-sector bodies, community organisations, landlords and households. Our commercial service is built around agreed specifications, a named contact and transparent reporting; our residential service offers friendly, thorough home cleaning.</p><p>Our branded fleet and trained teams are equipped to deliver regular contract cleaning as well as planned periodic and deep cleaning.</p>
<h3>Our approach</h3><ul class="ticks"><li>Understand your premises, people and operating hours</li><li>Agree specification and service standards in writing</li><li>Deliver with trained, supervised and appropriately vetted staff</li><li>Review performance with you on a regular basis</li></ul></div><img class="rounded" src="/assets/img/fleet.jpg" alt="FSC fleet and equipment" loading="lazy" width="700" height="394"></div></section>
<section class="sec alt"><div class="wrap"><h2>Our scale and credentials</h2>{stats()}{creds()}</div></section>
<section class="sec"><div class="wrap"><h2>Customer reviews</h2>{review_cards(REVIEWS[:3])}</div></section>{cta_band()}'''
page("/about-us", "About Us", "About Five Star Cleaners (FSC Cleaning & Facilities): commercial and residential cleaning built on reliability, safety and clear communication.", about)

# QUALITY
q = phero("Quality &amp; compliance", "We work with customers to understand their site requirements and agree safe working arrangements before cleaning begins.", "supervisor", '<a href="/">Home</a> / Quality &amp; compliance') + f'''
<section class="sec"><div class="wrap"><h2>A compliance-first approach</h2><div class="cards c4">
<article class="card"><h3>COSHH</h3><p>Safe use, dilution and storage of cleaning products, supported by risk assessments and staff training.</p></article>
<article class="card"><h3>RAMS</h3><p>Suitable risk assessments and method statements for relevant tasks and sites.</p></article>
<article class="card"><h3>Health and safety</h3><p>Working practices aligned with relevant UK health and safety duties and HSE guidance.</p></article>
<article class="card"><h3>Sensitive environments</h3><p>Site-specific safeguarding, access, vetting and hygiene arrangements.</p></article></div></div></section>
<section class="sec alt"><div class="wrap"><h2>Our credentials</h2>{creds()}<p class="small center">Insurance cover limits and further accreditations are provided on request during contract discussions.</p></div></section>
<section class="sec"><div class="wrap"><h2>Responsible cleaning</h2><p class="lead2">We aim to reduce unnecessary product use and waste through appropriate product selection, dosing and staff training. Our fleet includes 100% electric vans.</p></div></section>
<section class="sec alt"><div class="wrap"><p class="kicker">Why us</p><h2>Why choose Five Star Cleaners?</h2>{whygrid()}</div></section>{cta_band()}'''
page("/quality-compliance", "Quality & Compliance", "COSHH, RAMS, health and safety, safeguarding and SafeContractor: how Five Star Cleaners delivers safe, compliant cleaning.", q)

# CONTACT
ph = f'<p><strong>Phone</strong><br><a href="tel:{CFG["phone"].replace(" ","")}">{CFG["phone"]}</a></p>' if CFG["phone"] else ""
ar = f'<p><strong>Areas</strong><br>Commercial cleaning across {CFG["areas"]}. Contact us to discuss your premises and local team availability.</p>' if CFG["areas"] else "<p><strong>Areas</strong><br>Contact us to discuss your premises and local team availability.</p>"
ct = f'''<section class="page-hero"><div class="wrap"><p class="crumbs"><a href="/">Home</a> / Contact</p><h1>Speak to our team</h1><p class="lead">Request a quote or arrange a site survey. Tell us about your premises and we will come back with a clear proposal.</p></div></section>
<section class="sec"><div class="wrap two"><form class="form" data-subject="Commercial cleaning enquiry" id="enq"><h2>Commercial enquiry</h2>
<div class="row"><label>Enquiry type<select name="Enquiry type" id="f-type"><option value="quote">Request a quote</option><option value="survey">Arrange a site survey</option><option value="speak">Speak to our team</option></select></label><label>Sector<select name="Sector" id="f-sector"><option value="">Select…</option>{"".join(f'<option value="{k}">{v["t"]}</option>' for k,v in SECTORS.items())}<option value="other">Other</option></select></label></div>
<label>Service required<select name="Service" id="f-service"><option value="">Select…</option>{"".join(f'<option value="{k}">{v["t"]}</option>' for k,v in SERVICES.items())}</select></label>
<div class="row"><label>Your name<input name="Name" required autocomplete="name"></label><label>Organisation<input name="Organisation" required autocomplete="organization"></label></div>
<div class="row"><label>Email<input name="Email" type="email" required autocomplete="email"></label><label>Phone<input name="Phone" type="tel" autocomplete="tel"></label></div>
<div class="row"><label>Premises postcode<input name="Postcode" autocomplete="postal-code"></label><label>Approx. floor area / sites<input name="Size" placeholder="e.g. 1,500 m², 3 sites"></label></div>
<label>Operating hours &amp; preferred cleaning times<input name="Hours" placeholder="e.g. Mon–Fri, cleaning after 6pm"></label>
<label>Tell us about your requirements<textarea name="Details" rows="5"></textarea></label>
<button class="btn btn-gold" type="submit">Send enquiry</button><p class="small form-note">This opens your email app with your details ready to send. Prefer residential? <a href="/residential-cleaning#book">Use the residential booking form</a>.</p></form>
<aside class="panel"><h3>Contact details</h3><p><strong>Email</strong><br><a href="mailto:{CFG["email"]}">{CFG["email"]}</a></p>{ph}{ar}<p><strong>Reviews</strong><br><a href="{TP_URL}" target="_blank" rel="noopener">Read our Trustpilot reviews</a></p><img src="/assets/img/van.jpg" alt="" class="rounded" loading="lazy" width="400" height="533" style="max-height:260px;object-fit:cover;width:100%"></aside></div></section>'''
page("/contact", "Contact", "Request a quote, arrange a site survey or speak to the Five Star Cleaners team.", ct)

# 404
os.makedirs(OUT, exist_ok=True)
nf = f'<section class="page-hero"><div class="wrap"><h1>Page not found</h1><p class="lead">Sorry, we could not find that page.</p><a class="btn btn-gold" href="/">Back to home</a></div></section>'
page("/404", "Page not found", "Page not found", nf)

# sitemap
urls = ["/"] + [p for _, p in NAV[1:]] + [f"/services/{k}" for k in SERVICES] + [f"/sectors/{k}" for k in SECTORS]
open(os.path.join(OUT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f'<url><loc>{CFG["site_url"]}{u if u!="/" else ""}</loc></url>' for u in urls) + "</urlset>")
open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {CFG['site_url']}/sitemap.xml\n")
print("pages built")
