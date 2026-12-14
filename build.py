#!/usr/bin/env python3
"""Static site generator for Five Star Cleaners (FSC Cleaning & Facilities)."""
import os, html, sys, re
OUT = sys.argv[1]

# ---------- CONFIG: edit here, then re-run. Leave a value as None to hide it. ----------
CFG = dict(
    email="info@fivestarcleaners.uk",
    phone="020 8064 3560",
    address_html="20 Damory House, London, SE16 2EZ",
    areas="London",
    # Paste the Business Unit ID from Trustpilot (Integrations > TrustBox > copy code > data-businessunit-id)
    # to switch the reviews to the live Trustpilot widget. None = use the saved reviews below.
    trustbox_id=None,
    site_url="https://fivestarcleaners.vercel.app",   # change to the live domain
)
TP_URL = "https://uk.trustpilot.com/review/fivestarcleaners.uk"
# Checked against the live profile on 2026-12-14: TrustScore 4.0 "Great", 21 reviews, 81% five-star.
TP_SCORE, TP_COUNT, TP_FIVE = "4.0", 21, 81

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
 "property-cleaning": dict(t="Property cleaning", d="Prepare properties for their next occupants with cleaning tailored to handover requirements.", cta="Explore Property Cleaning", page_cta="Request a quote",
   intro="For landlords, agents and property managers: end-of-tenancy, handover and communal-area cleaning to the standard your next occupants expect.",
   inc=["End-of-tenancy and handover cleans","Communal areas, stairwells and entrances","Post-refurbishment and builders cleans","Probate and clearance cleans","Void property preparation","Checklist-based completion"],
   ben=["Quick turnaround between occupants","Consistent standards across a portfolio","Clear, itemised scope"]),
}

SERVICES["contract-cleaning"].update(img="fleet",ox="12% 40%",z=1.15)
SERVICES["office-cleaning"].update(img="office",ox="62% 45%",z=1.0)
SERVICES["deep-cleaning"].update(img="van",ox="22% 44%",z=2.0)
SERVICES["property-cleaning"].update(img="kitchen",ox="50% 50%",z=1.0)

SECTORS = {
 "education": dict(t="Education & Nurseries", h1="School and nursery cleaning services in London", tag="Creating cleaner, safer spaces for learning", d="Tailored cleaning for schools, nurseries and early years settings, with attention to hygiene, safeguarding and the school day.", cta="Discover education cleaning", img="nursery",
   body="A well-maintained learning environment supports the wellbeing of pupils, teachers, staff and visitors, and helps establishments maintain professional standards of cleanliness and hygiene. Drawing on our established experience within early years educational settings, we offer tailored cleaning solutions designed around the requirements of schools, nurseries and other educational establishments.",
   pts=["Daily scheduled cleaning and classroom cleaning","Washroom hygiene, staffroom and communal area cleaning","Kitchen cleaning","Periodic or deep cleaning","Additional and ad hoc cleaning support","Cleaning schedules tailored to educational environments"],
   extra="""<h3>Quality and safeguarding</h3><p>We recognise the importance of safeguarding, accountability and appropriate working practices within educational settings. Our approach incorporates structured cleaning schedules, supervisory support, performance monitoring, quality assurance and responsive communication with site management.</p>
<h3>Proven early years experience</h3><p>Our ongoing partnership with God&rsquo;s Grace Day Care Nursery, established in September 2022, demonstrates our commitment to maintaining high standards within an early years environment. The nursery has renewed its contract with us, and we have provided emergency cleans and arranged cover at short notice when needed.</p><p><a class="go" href="/case-studies#gods-grace">Read the nursery case study <i>&rarr;</i></a></p>
<h3>Cleaning built around your establishment</h3><p>Every educational establishment is different. We work with clients to understand their operational requirements, cleaning priorities, premises and schedules. Contact us to discuss a tailored cleaning proposal for your school or nursery.</p>"""),
 "offices": dict(t="Commercial & Corporate", h1="Commercial and office cleaning in London", tag="Professional cleaning for productive, welcoming workplaces", d="Cleaning schedules built around your premises, opening hours and operational needs.", cta="Discover workplace cleaning", img="office",
   body="We work with businesses to develop cleaning schedules around their premises, opening hours and operational needs. Our approach combines reliable service delivery, supervisory oversight and responsive communication. Contact us to discuss a tailored commercial cleaning proposal.",
   pts=["Daily or periodic office cleaning","Meeting rooms, reception and breakout areas","Kitchens and washrooms","Out-of-hours and early-morning options","Consumables supply and restocking","Periodic deep cleans"]),
 "property": dict(t="Property & Estate Agency", h1="Cleaning services for estate agents and property managers", tag="Your Property. Your Reputation. Our Responsibility.", d="Professional cleaning for estate agents, landlords, letting agents and property management companies.", cta="Discover property cleaning", img="kitchen",
   body="In the property industry, first impressions matter. We provide professional property cleaning solutions designed to support estate agents, landlords, letting agents and property management companies. We understand the pressures of property handovers, changing schedules and demanding deadlines, and the importance of presenting properties to a high standard.",
   pts=["End-of-tenancy, pre-tenancy and pre-sale property cleaning","Deep cleaning and communal area cleaning","Scheduled contract cleaning","Responsive additional cleaning"],
   extra="""<p>Through our established relationships with London estate agencies, we understand the importance of working around client requirements and supporting the property lifecycle. Whether you require an individual property clean or an ongoing partnership, we can develop a service tailored to your business. Speak to our team about becoming your preferred cleaning contractor.</p><figure class="quote"><span class="stars">★★★★★</span><blockquote>“They&rsquo;re always so kind, attentive, and really listen to what you need. Super flexible with scheduling too, which makes everything so easy.”</blockquote><figcaption>Ayisha Shazzadur, Alex &amp; Matteo Estate Agents · Trustpilot, 19 March 2026</figcaption></figure><p><a class="go" href="/case-studies#alex-matteo">Alex &amp; Matteo case study <i>&rarr;</i></a> &nbsp; <a class="go" href="/case-studies#kfh">KFH partnership profile <i>&rarr;</i></a></p>"""),
 "healthcare": dict(t="Healthcare & Medical", h1="Healthcare cleaning &ndash; in development", tag="Supporting cleaner, safer healthcare environments", d="Healthcare cleaning is in development. Register your interest and we will keep you informed.", cta="Register your interest", img="supervisor", gated=True,
   body="We recognise that cleanliness within healthcare environments plays an important role in infection prevention, patient wellbeing, staff safety and public confidence. We are developing a healthcare cleaning offer built around professionalism, accountability, attention to detail and an understanding of the individual requirements of healthcare providers.",
   pts=["GP surgeries and medical centres","Dental practices and private healthcare clinics","Care homes, nursing homes and residential care facilities","Physiotherapy and rehabilitation centres","Community healthcare and mental health facilities"]),
 "specialist": dict(t="Specialist Cleaning", h1="Deep and specialist cleaning in London", tag="Flexible, sensitive and carefully assessed", d="We welcome enquiries for deep cleaning and specialist cleaning requirements, subject to site assessment.", cta="Discuss a specialist clean", img="fleet",
   body="Some environments require additional attention, flexibility and a sensitive approach. Five Star Cleaners welcomes enquiries for deep cleaning and specialist cleaning requirements, subject to an assessment of the site, scope and appropriate resources.",
   pts=["Deep cleaning of high-use areas","Post-event and periodic cleaning programmes","Site assessment before scope is agreed","Appropriate equipment and trained staff for the task"]),
 "community-and-faith": dict(t="Community and faith", tag="Caring for shared spaces", d="Keep facilities welcoming for congregations, community groups and visitors.", cta="Discover community cleaning", img="van",
   body="Places of worship, community halls and charity premises are used by many people and often at unusual times. We work around services, events and bookings to keep shared spaces clean and welcoming.",
   pts=["Cleaning around services, events and hire bookings","Halls, worship spaces, kitchens and washrooms","Respectful, site-sensitive working","Pre- and post-event cleans","Flexible schedules","Periodic deep cleaning"]),
 "retail": dict(t="Retail", tag="Presentation that supports your brand", d="General overview of cleaning support for shops, showrooms and retail units.", cta="Discuss retail cleaning", img="fleet", other=True,
   body="Retail premises need to look their best for customers every day. Here is an overview of the cleaning support we can plan for retail environments.",
   pts=["Pre-opening and after-hours cleaning","Shop floors, fitting rooms and customer washrooms","Glass, entrances and display areas","Periodic floor scrubbing and deep cleans","Waste and consumables management"]),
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

def stars_score(): return '<span class="stars" aria-label="4.0 out of 5 stars">★★★★<span class="off">★</span></span>'

def header(active):
    links = "".join('<a href="%s"%s>%s</a>' % (h, ' class="active" aria-current="page"' if h == active else "", t) for t, h in NAV)
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap"><span>Professional cleaning across London · Commercial &amp; residential</span><span><a href="{TP_URL}" target="_blank" rel="noopener">★ 4.0 on Trustpilot</a> &nbsp;·&nbsp; <a href="tel:{CFG["phone"].replace(" ","")}">{CFG["phone"]}</a> &nbsp;·&nbsp; <a href="mailto:{CFG["email"]}">{CFG["email"]}</a></span></div></div>
<header class="site-header"><div class="wrap bar">
<a class="logo" href="/" aria-label="FSC Cleaning &amp; Facilities – home"><img src="/assets/img/01_FSC_Primary_Navy_Gold.svg" alt="FSC Cleaning &amp; Facilities" width="120" height="87"></a>
<button class="menu-btn" aria-expanded="false" aria-controls="nav" aria-label="Menu"><span></span><span></span><span></span></button>
<nav id="nav" aria-label="Main">{links}<a class="btn btn-gold nav-cta" href="/contact?type=quote">Request a quote</a></nav>
</div></header>'''

def footer(badge=True):
    tel=CFG["phone"].replace(" ","")
    return f'''<footer class="site-footer"><div class="wrap grid4">
<div><img src="/assets/img/02_FSC_Dark_Background_White_Gold.svg" alt="FSC Cleaning &amp; Facilities" width="140" height="101" loading="lazy">
<p>Exceptional cleaning. Trusted partnerships.</p></div>
<div><h3>Services</h3><ul>{"".join(f'<li><a href="/services/{k}">{v["t"]}</a></li>' for k,v in SERVICES.items())}<li><a href="/residential-cleaning">Residential cleaning</a></li></ul></div>
<div><h3>Sectors</h3><ul>{"".join(f'<li><a href="/sectors/{k}">{v["t"]}</a></li>' for k,v in SECTORS.items())}</ul></div>
<div><h3>Contact</h3><ul><li><a href="tel:{tel}">{CFG["phone"]}</a></li><li><a href="mailto:{CFG["email"]}">{CFG["email"]}</a></li><li><address>{CFG["address_html"]}</address></li><li>Serving {CFG["areas"]}</li></ul>
<h3 style="margin-top:26px">Company</h3><ul><li><a href="/about-us">About us</a></li><li><a href="/case-studies">Case studies</a></li><li><a href="/quality-compliance">Quality &amp; compliance</a></li><li><a href="/sustainability">Sustainability</a></li></ul></div>
</div>
{'<div class="wrap badges"><img src="/assets/img/safecontractor.png" alt="SafeContractor" width="415" height="75" loading="lazy"><span>SafeContractor approved contractor</span></div>' if badge else ''}
<div class="wrap legal"><span>© 2026 FSC Cleaning &amp; Facilities (Five Star Cleaners). All rights reserved.</span><a href="{TP_URL}" rel="noopener" target="_blank">Reviews on Trustpilot</a></div></footer>'''

def page(path, title, desc, body, active=None, hero_img=None):
    full = f'''<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | Five Star Cleaners</title><meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{CFG["site_url"]}{path if path!="/" else ""}">
<meta property="og:title" content="{esc(title)} | Five Star Cleaners"><meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="{CFG["site_url"]}/assets/img/fleet.jpg">
<link rel="icon" href="/favicon.ico"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><meta name="theme-color" content="#002346">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600&family=Hanken+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet"><link rel="stylesheet" href="/assets/style.css"><script type="application/ld+json">{{"@context":"https://schema.org","@type":"LocalBusiness","name":"Five Star Cleaners (FSC Cleaning & Facilities)","url":"{CFG["site_url"]}","telephone":"+442080643560","email":"{CFG["email"]}","areaServed":"London","address":{{"@type":"PostalAddress","streetAddress":"20 Damory House","addressLocality":"London","postalCode":"SE16 2EZ","addressCountry":"GB"}}}}</script></head><body>
{header(active or path)}
<main id="main">{body}</main>
{footer(path != "/")}
{'<script async src="https://widget.trustpilot.com/bootstrap/v5/tp.widget.bootstrap.min.js"></script>' if "trustpilot-widget" in body else ""}<script src="/assets/site.js" defer></script></body></html>'''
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
    items=[(CFG["areas"],"Area served"),("Since 2022","Ongoing client partnerships"),(f"{TP_SCORE} / 5",f"Trustpilot TrustScore ({TP_COUNT} reviews)"),(f"{TP_FIVE}%","Of Trustpilot reviews are 5-star")]
    return '<div class="stats">' + "".join(f'<div><strong>{v}</strong><span>{l}</span></div>' for v, l in items) + '</div>'

def trustbox(rs):
    # Official Trustpilot TrustBox: always up to date, shows every review, links to the live profile.
    carousel = len(rs) <= 4
    tmpl, height = ("53aa8912dec7e10d38f59f36", "260px") if carousel else ("539ad60defb9600b94d7df2c", "700px")
    return (f'<div class="tp-live"><div class="trustpilot-widget" data-locale="en-GB" data-template-id="{tmpl}" '
            f'data-businessunit-id="{CFG["trustbox_id"]}" data-style-height="{height}" data-style-width="100%" '
            f'data-theme="light" data-stars="1,2,3,4,5" data-review-languages="en">'
            f'<a href="{TP_URL}" target="_blank" rel="noopener">Read our reviews on Trustpilot</a></div></div>')

def review_cards(rs=REVIEWS):
    if CFG["trustbox_id"]: return trustbox(rs)
    cards="".join(f'<figure class="rcard">{stars()}<blockquote>{esc(q)}</blockquote><figcaption><span class="av">{esc(n[0])}</span><span><strong>{esc(n)}</strong><small>{d} · {esc(t)}</small></span></figcaption></figure>' for n,d,t,q in rs)
    return f'<div class="rev-wrap"><div class="rev-score"><strong>{TP_SCORE}</strong><a class="starlink" href="{TP_URL}" target="_blank" rel="noopener" aria-label="View our Trustpilot profile">{stars_score()}</a><span>“Great” · {TP_COUNT} reviews on Trustpilot</span><a class="go" href="{TP_URL}" target="_blank" rel="noopener">Read all reviews <i>→</i></a></div><div class="rev-grid">{cards}</div></div>'
def _old_review_cards(rs=REVIEWS):
    return '<div class="cards c3">' + "".join(f'<figure class="card review">{stars()}<blockquote>“{esc(q)}”</blockquote><figcaption><strong>{esc(n)}</strong> · {d}<br><small>{esc(t)}</small></figcaption></figure>' for n, d, t, q in rs) + "</div>" + f'<p class="center small">Genuine customer reviews from <a href="{TP_URL}" target="_blank" rel="noopener">Trustpilot</a>. Rated 4.0 “Great” from 21 reviews.</p>'

def creds():
    return '''<div class="creds"><div class="cred"><strong>COSHH</strong><span>Safe use, dilution and storage of products</span></div>
<div class="cred"><strong>DBS</strong><span>Checks arranged where required and eligible</span></div>
<div class="cred"><strong>Insured</strong><span>Details provided during contract discussions</span></div>
<div class="cred"><strong>{TP_SCORE} / 5</strong><span>Trustpilot &ldquo;Great&rdquo; from {TP_COUNT} reviews</span></div></div>'''

def cs_cards():
    return f'''<div class="cs-grid">
<a class="cs-card" href="/case-studies#gods-grace"><div class="im"><img src="/assets/img/nursery.jpg" alt="God's Grace Day Care Nursery, South Bermondsey" loading="lazy"></div><div class="bd"><span class="tag">Education &amp; early years · since Sept 2022</span><h3>God&rsquo;s Grace Day Care Nursery</h3><p>Daily contract cleaning, renewed by the nursery, with emergency cleans and short-notice cover.</p><span class="go">Read the case study <i>&rarr;</i></span></div></a>
<a class="cs-card" href="/case-studies#alex-matteo"><div class="im logo am"><img src="/assets/img/logo-alexmatteo.png" alt="Alex &amp; Matteo Estate Agents" loading="lazy"></div><div class="bd"><span class="tag">Property &amp; estate agency · since Aug 2022</span><h3>Alex &amp; Matteo Estate Agents</h3><p>A flexible, responsive cleaning partnership supporting a busy Bermondsey estate agency.</p><span class="go">Read the case study <i>&rarr;</i></span></div></a>
<a class="cs-card" href="/case-studies#kfh"><div class="im logo kfh"><img src="/assets/img/logo-kfh.jpg" alt="Kinleigh Folkard &amp; Hayward (KFH)" loading="lazy"></div><div class="bd"><span class="tag">Property &amp; estate agency · since Oct 2022</span><h3>Kinleigh Folkard &amp; Hayward</h3><p>An approved cleaning contractor for an established London estate agency.</p><span class="go">Read the profile <i>&rarr;</i></span></div></a>
<a class="cs-card" href="/sectors/property"><div class="im wink"><img src="/assets/img/logo-winkworth.svg" alt="Winkworth" loading="lazy"></div><div class="bd"><span class="tag">Property &amp; estate agency</span><h3>Winkworth</h3><p>Dependable property cleaning for estate agency teams across London.</p><span class="go">Property cleaning <i>&rarr;</i></span></div></a>
</div>'''

# ---------------- pages ----------------
# HOME
home = f'''<section class="hero"><img class="bg" src="/assets/img/team-meeting.jpg" alt="An FSC team member meeting a client over coffee" width="1536" height="1024" fetchpriority="high"><div class="wrap"><div class="hero-copy">
<p class="eyebrow">Professional cleaning across London</p>
<h1>Exceptional Cleaning.<br><em>Trusted Partnerships.</em></h1>
<p class="lead">Professional cleaning solutions for businesses, educational establishments and property professionals across London.</p>
<p class="tagline">Professional standards. Measurable performance. Lasting relationships.</p>
<div class="cta-row"><a class="btn btn-gold" href="/contact?type=quote">Request a Quote</a><a class="btn btn-ghost-light" href="/contact?type=survey">Arrange a Site Survey</a></div>
<p class="hero-links"><a href="/residential-cleaning">Looking for a home clean? Book residential cleaning &rarr;</a></p></div></div></section>
<section class="proof"><div class="wrap proof-in"><div class="sc"><img src="/assets/img/safecontractor.png" alt="SafeContractor" width="415" height="75"><span>SafeContractor approved contractor</span></div>
<figure class="pq"><blockquote>&ldquo;We have continued to retain their services due to the consistent quality of their work, reliability, professionalism and commitment to meeting the needs of our nursery.&rdquo;</blockquote><figcaption><strong>Mr Iyiola Ajala</strong>, Nursery Overseer, God&rsquo;s Grace Day Care Nursery<br><span>Contract renewed &middot; emergency cleans &middot; short-notice cover</span> &nbsp;<a class="go" href="/case-studies#gods-grace">Read the case study <i>&rarr;</i></a></figcaption></figure></div></section>
<section class="sec"><div class="wrap split"><div><p class="kicker">About us</p><h2>More than a cleaning company. Your trusted cleaning partner.</h2><p>Five Star Cleaners provides tailored professional cleaning solutions to businesses, educational establishments, estate agents, property managers and residential clients across London. We combine experienced cleaning professionals, structured operational management, quality assurance and a customer-focused approach to deliver reliable and consistent services.</p><p>Our business is built on long-term relationships, accountability and a commitment to maintaining high standards. From daily contract cleaning to responsive property cleaning, we develop solutions that align with your environment, operational needs and expectations.</p><a class="btn btn-navy" href="/about-us">About Five Star Cleaners</a></div><img class="rounded" src="/assets/img/supervisor.jpg" alt="An FSC team member with a clipboard in a modern office" loading="lazy" width="800" height="600" style="aspect-ratio:4/3;object-position:30% 30%"></div></section>
<section id="services" class="sec alt"><div class="wrap"><p class="kicker">Services</p><h2>Explore our exceptional services</h2><p class="lead2">Discover cleaning solutions for your premises, from regular contract cleaning to planned deep cleaning.</p>
{svc_rows()}</div></section>
<section class="sec dark"><div class="wrap"><p class="kicker">Sectors</p><h2>Sectors we support</h2><p class="lead2">Cleaning planned around the way each type of building is actually used.</p>
{sector_cols(list(SECTORS.items())[:4])}
<p class="center"><a class="btn btn-gold" href="/sectors">View all sectors</a></p></div></section>
<section class="sec"><div class="wrap"><p class="kicker">Our clients &amp; partnerships</p><h2>Trusted by businesses across London</h2><p class="lead2">We take pride in the professional relationships we have built with organisations across London&rsquo;s property and education sectors.</p>{cs_cards()}</div></section>
<section class="sec alt"><div class="wrap"><p class="kicker">At a glance</p><h2>Trusted across London</h2><p class="lead2">Long-standing client partnerships and genuine customer feedback.</p>{stats()}</div></section>
<section class="sec"><div class="wrap"><p class="kicker">Why us</p><h2>Why choose Five Star Cleaners?</h2>{whygrid()}</div></section>
<section class="sec alt"><div class="wrap two"><div><p class="kicker">Compliance</p><h2>A compliance-first approach</h2><p class="lead2">We work with customers to understand their site requirements and agree safe working arrangements before cleaning begins.</p><a class="btn btn-navy" href="/quality-compliance">Quality &amp; compliance</a></div><ul class="ticks"><li><strong>COSHH</strong> – safe use, dilution and storage of cleaning products, supported by risk assessments and staff training.</li><li><strong>RAMS</strong> – suitable risk assessments and method statements for relevant tasks and sites.</li><li><strong>Health and safety</strong> – working practices aligned with relevant UK health and safety duties and HSE guidance.</li><li><strong>Sensitive environments</strong> – site-specific safeguarding, access, vetting and hygiene arrangements.</li></ul></div></section>
<section class="sec"><div class="wrap"><p class="kicker">Reviews</p><h2>What our customers say</h2>{review_cards(REVIEWS[:4])}</div></section>
<section class="sec alt"><div class="wrap center"><h2 style="margin-left:auto;margin-right:auto">Looking for a home clean?</h2><p class="lead2" style="margin:0 auto 1.6em">We also provide trusted residential cleaning, including regular cleans, deep cleans, end-of-tenancy and move-in cleans.</p><a class="btn btn-gold" href="/residential-cleaning">Book residential cleaning</a></div></section>
{cta_band()}'''
page("/", "Professional Cleaning Company London", "Five Star Cleaners provides professional commercial, nursery and property cleaning services across London. Reliable cleaning solutions tailored to your business. Request a quote.", home)

# RESIDENTIAL
res_svcs = [("Regular home cleaning","Weekly or fortnightly cleans to keep your home fresh."),("Deep cleaning","A thorough top-to-bottom clean, ideal for a seasonal reset."),("End of tenancy","Handover cleaning to help meet inventory and agent requirements."),("Move-in cleaning","Start in a clean, fresh home before the boxes arrive."),("Probate and clearance cleans","Careful, thorough cleaning of properties after bereavement or clearance."),("Post-build and refurbishment","Remove dust and debris after builders have finished.")]
res = phero("Residential cleaning you can rely on", "Friendly, thorough home cleaning from a team our customers rate “Great” on Trustpilot. Cleaners bring their own products and equipment.", "kitchen", '<a href="/">Home</a> / Residential', '<a class="btn btn-gold" href="#book">Book residential cleaning</a><a class="btn btn-ghost-light" href="'+TP_URL+'" target="_blank" rel="noopener">Read our reviews</a>') + f'''
<section class="sec"><div class="wrap"><h2>Our residential services</h2><div class="cards c3">{"".join(f'<article class="card"><h3>{t}</h3><p>{d}</p></article>' for t,d in res_svcs)}</div></div></section>
<section class="sec alt"><div class="wrap"><p class="kicker">Optional extras</p><h2>Add an extra to any clean</h2><p class="lead2">Carpet, upholstery and mattress cleaning are available as optional extras. Select them in the booking form below and we will confirm availability and pricing with your quote.</p><div class="cards c3"><article class="card"><h3>Carpet cleaning</h3><p>Refresh carpets and rugs while we are already at your home.</p></article><article class="card"><h3>Upholstery cleaning</h3><p>Sofas, armchairs and other fabric furniture, cleaned as an add-on.</p></article><article class="card"><h3>Mattress cleaning</h3><p>Freshen up your mattresses as part of a regular, deep or move-in clean.</p></article></div></div></section>
<section class="sec"><div class="wrap"><h2>What residential customers say</h2>{review_cards()}</div></section>
<section id="book" class="sec"><div class="wrap narrow"><h2>Book residential cleaning</h2><p class="lead2">Tell us about your home and we will confirm availability and a price.</p>
<form class="form" data-subject="Residential cleaning booking"><input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true"><input type="hidden" name="Enquiry type" value="Residential booking">
<div class="row"><label>Full name<input name="Name" required autocomplete="name"></label><label>Phone<input name="Phone" type="tel" required autocomplete="tel"></label></div>
<div class="row"><label>Email<input name="Email" type="email" required autocomplete="email"></label><label>Postcode<input name="Postcode" required autocomplete="postal-code"></label></div>
<div class="row"><label>Service<select name="Service"><option>Regular home cleaning</option><option>Deep cleaning</option><option>End of tenancy</option><option>Move-in cleaning</option><option>Probate / clearance clean</option><option>Post-build clean</option></select></label><label>Preferred date<input name="Preferred date" type="date"></label></div>
<div class="row"><label>Bedrooms<select name="Bedrooms"><option>Studio</option><option>1</option><option>2</option><option selected>3</option><option>4</option><option>5+</option></select></label><label>Bathrooms<select name="Bathrooms"><option>1</option><option>2</option><option>3+</option></select></label></div>
<fieldset class="extras"><legend>Optional extras</legend><label class="chk"><input type="checkbox" name="Optional extras" value="Carpet cleaning"> Carpet cleaning</label><label class="chk"><input type="checkbox" name="Optional extras" value="Upholstery cleaning"> Upholstery cleaning</label><label class="chk"><input type="checkbox" name="Optional extras" value="Mattress cleaning"> Mattress cleaning</label></fieldset>
<label>Anything else we should know?<textarea name="Notes" rows="4"></textarea></label><button class="btn btn-gold" type="submit">Send booking request</button><p class="small form-note">We will reply as soon as we can. Prefer to talk? Call <a href="tel:{CFG["phone"].replace(" ","")}">{CFG["phone"]}</a> or email <a href="mailto:{CFG["email"]}">{CFG["email"]}</a>.</p></form></div></section>'''
page("/residential-cleaning", "Residential Cleaning", "Book trusted residential cleaning: regular, deep, end-of-tenancy, move-in and probate cleans. Rated Great on Trustpilot.", res)

# COMMERCIAL
com = phero("Commercial cleaning, built around your business", "Contract, office, deep and property cleaning with agreed specifications, a named contact and clear reporting.", "supervisor", '<a href="/">Home</a> / Commercial', '<a class="btn btn-gold" href="/contact?type=quote">Request a quote</a><a class="btn btn-ghost-light" href="/contact?type=survey">Arrange a site survey</a>') + f'''
<section class="sec"><div class="wrap"><h2>Our services</h2>{svc_rows()}</div></section>
<section class="sec alt"><div class="wrap"><h2>How we work with you</h2><ol class="steps"><li><strong>Site survey</strong>We visit, understand your premises, people and hours.</li><li><strong>Specification</strong>We agree a written scope, frequencies and service standards.</li><li><strong>Mobilisation</strong>Risk assessments, inductions and a named contact in place.</li><li><strong>Service &amp; review</strong>Agreed service checks and performance measures, reviewed with you.</li></ol></div></section>
<section class="sec"><div class="wrap"><p class="kicker">Why us</p><h2>Why choose Five Star Cleaners?</h2>{whygrid()}</div></section>
<section class="sec alt"><div class="wrap"><h2>Sectors we support</h2><div class="chips">{"".join(f'<a href="/sectors/{k}">{v["t"]}</a>' for k,v in SECTORS.items())}</div></div></section>{cta_band(residential=False)}'''
page("/commercial-cleaning", "Commercial Cleaning", "Commercial cleaning tailored to your premises, people and operating hours: contract, office, deep and property cleaning.", com)

# SERVICE PAGES
for k, v in SERVICES.items():
    others = "".join(f'<a href="/services/{a}">{b["t"]}</a>' for a, b in SERVICES.items() if a != k)
    b = phero(v["t"], v["d"], v["img"], f'<a href="/">Home</a> / <a href="/commercial-cleaning">Commercial</a> / {v["t"]}', f'<a class="btn btn-gold" href="/contact?type=quote&amp;service={k}">{v.get("page_cta", v["cta"])}</a>') + f'''
<section class="sec"><div class="wrap two"><div><h2>About this service</h2><p>{v["intro"]}</p><h3>What can be included</h3><ul class="ticks">{"".join(f"<li>{i}</li>" for i in v["inc"])}</ul></div>
<aside class="panel"><h3>Benefits</h3><ul class="ticks">{"".join(f"<li>{i}</li>" for i in v["ben"])}</ul><h3>How to enquire</h3><p>Request a quote or arrange a site survey. We will agree scope, frequency and standards with you.</p><a class="btn btn-gold" href="/contact?type=quote&amp;service={k}">{v.get("page_cta", v["cta"])}</a></aside></div></section>
<section class="sec alt"><div class="wrap"><h2>Other services</h2><div class="chips">{others}</div></div></section>{cta_band()}'''
    page(f"/services/{k}", v["t"], v["d"], b, active="/commercial-cleaning")

# SECTORS
sec_cards = sector_cols
items = list(SECTORS.items())
sp = phero("Sectors we support", "Cleaning designed around how each building is used, with service standards agreed with you.", "team-meeting", '<a href="/">Home</a> / Sectors') + f'''
<section class="sec dark"><div class="wrap"><h2>Our core sectors</h2>{sec_cards(items[:4])}</div></section>
<section class="sec alt"><div class="wrap"><h2>More sectors</h2><p class="lead2">Specialist cleaning, plus general overviews of the support we can plan for other sectors.</p>{sec_cards(items[4:])}</div></section>{cta_band()}'''
page("/sectors", "Sectors", "Cleaning for education and nurseries, commercial and corporate, property and estate agency, specialist cleaning and more across London.", sp)

for k, v in SECTORS.items():
    note = '<p class="notice">This is a general overview of the support we can plan for this sector. Please <a href="/contact">contact us</a> to discuss your requirements.</p>' if v.get("other") else ""
    gate = '<p class="notice"><strong>Healthcare cleaning &ndash; in development.</strong> We are not yet operating in healthcare settings and do not claim existing healthcare clients or approvals. Specialist services will be subject to site assessment, appropriate staff training, suitable equipment and agreed protocols.</p>' if v.get("gated") else ""
    b = phero(v.get("h1", v["t"]), v["tag"] + ". " + v["d"], v["img"], f'<a href="/">Home</a> / <a href="/sectors">Sectors</a> / {v["t"]}', f'<a class="btn btn-gold" href="/contact?type=quote&amp;sector={k}">{v["cta"]}</a>') + f'''
<section class="sec"><div class="wrap two"><div><h2>{v["t"]} cleaning</h2><p>{v["body"]}</p>{note}{gate}<h3>{"Environments we aim to support" if v.get("gated") else "What we can plan for you"}</h3><ul class="ticks">{"".join(f"<li>{i}</li>" for i in v["pts"])}</ul>{v.get("extra","")}</div>
<aside class="panel"><h3>How to enquire</h3><p>Request a quote or arrange a site survey. We will agree the right schedule and standards for your premises.</p><a class="btn btn-gold" href="/contact?type=quote&amp;sector={k}">{v["cta"]}</a><a class="btn btn-navy" href="/contact?type=survey">Arrange a site survey</a></aside></div></section>
<section class="sec alt"><div class="wrap"><p class="kicker">Why us</p><h2>Why choose Five Star Cleaners?</h2>{whygrid(WHY[:4])}</div></section>{cta_band()}'''
    page(f"/sectors/{k}", re.sub("<[^>]+>|&[a-z]+;","",v.get("h1", v["t"] + " cleaning")).replace("  "," "), v["d"], b, active="/sectors")

# CASE STUDIES
def facts(rows): return '<dl class="facts">'+"".join(f'<div><dt>{k}</dt><dd>{v}</dd></div>' for k,v in rows)+'</dl>'
cs = phero("Case studies", "Real client relationships and the services we deliver.", "fleet", '<a href="/">Home</a> / Case studies') + f'''
<section class="sec"><div class="wrap narrow">
<article id="gods-grace" class="cs-art"><p class="kicker">Education &amp; early years</p><h2>God&rsquo;s Grace Day Care Nursery</h2><p class="lead2">Creating a clean, safe and healthy learning environment</p>
<img class="rounded wide" src="/assets/img/nursery.jpg" alt="God's Grace Day Care Nursery, Ilderton Road, South Bermondsey" loading="lazy" width="1200" height="820">
{facts([("Sector","Education &amp; early years"),("Location","South Bermondsey, London"),("Working together","Since September 2022"),("Service","Ongoing daily contract cleaning"),("Premises","Approx. 280 m², up to 40 children"),("Team","Assigned cleaning operative and supervisor")])}
<h3>The client and challenge</h3><p>God&rsquo;s Grace Day Care Nursery provides early years education and childcare for up to 40 children within approximately 280 square metres of premises. The nursery required a reliable and professional cleaning partner to maintain consistently high standards of cleanliness and hygiene, with attention to safeguarding, reliability and the needs of children, staff, parents and visitors.</p>
<h3>Our solution</h3><p>Since September 2022, Five Star Cleaners has delivered a dedicated cleaning service five days a week, supported by an assigned cleaning operative and supervisor. Our tailored programme provides 15 hours of cleaning weekly across three classrooms, two washrooms (13 cubicles and urinals), two kitchens, a staffroom, communal corridors, staircases and external playground areas. Our approach combines structured cleaning schedules, supervisory oversight, quality monitoring and responsive communication, with additional support as required.</p>
<h3>The results</h3><ul class="ticks"><li><strong>Contract renewed</strong> &ndash; the nursery has renewed its contract with Five Star Cleaners.</li><li><strong>Emergency cleans</strong> &ndash; provided whenever the nursery needed them.</li><li><strong>Short-notice cover</strong> &ndash; cover arranged at short notice to keep the service consistent.</li></ul>
<figure class="quote"><blockquote>“We are very pleased with the services we have received from Five Star Cleaners. We have continued to retain their services due to the consistent quality of their work, reliability, professionalism and commitment to meeting the needs of our nursery.”</blockquote><figcaption>Mr Iyiola Ajala, Nursery Overseer, God&rsquo;s Grace Day Care Nursery</figcaption></figure>
<p>Looking for a reliable cleaning partner for your school or nursery?</p><p><a class="btn btn-gold" href="/contact?type=quote&amp;sector=education">Discuss a similar requirement</a></p></article>

<article id="alex-matteo" class="cs-art"><p class="kicker">Property &amp; estate agency</p><h2>Alex &amp; Matteo Estate Agents</h2><p class="lead2">Supporting estate agents with reliable, professional cleaning services</p>
<div class="logo-tile am"><img src="/assets/img/logo-alexmatteo.png" alt="Alex &amp; Matteo Estate Agents" loading="lazy"></div>
{facts([("Sector","Property &amp; estate agency"),("Location","Bermondsey, London"),("Working together","Since August 2022"),("Service","Ongoing relationship")])}
<h3>The client</h3><p>Alex &amp; Matteo Estate Agents operates within the London residential property market. Presenting properties to a high standard is an important part of delivering an excellent customer experience for landlords, tenants, vendors and prospective purchasers.</p>
<h3>The challenge</h3><p>Estate agents require dependable cleaning partners who understand the fast-paced nature of the property industry and the importance of flexibility, communication and attention to detail. Cleaning requirements can change at short notice, making responsiveness essential.</p>
<h3>Our solution</h3><p>Since August 2022, Five Star Cleaners has maintained an ongoing working relationship with Alex &amp; Matteo Estate Agents. Our service approach focuses on flexible scheduling, professional standards, responsive communication, attention to individual client requirements, reliability and building long-term working relationships.</p>
<h3>The results</h3><p>Our continued partnership demonstrates the value of delivering a dependable and responsive cleaning service that understands the operational needs of estate agency professionals.</p>
<figure class="quote">{stars()}<blockquote>“They&rsquo;re always so kind, attentive, and really listen to what you need. Super flexible with scheduling too, which makes everything so easy.”</blockquote><figcaption>Ayisha Shazzadur, Alex &amp; Matteo Estate Agents · Trustpilot, 19 March 2026</figcaption></figure>
<p><a class="btn btn-gold" href="/contact?type=quote&amp;sector=property">Discuss a similar requirement</a></p></article>

<article id="kfh" class="cs-art"><p class="kicker">Partnership profile</p><h2>Kinleigh Folkard &amp; Hayward (KFH)</h2><p class="lead2">An approved cleaning contractor for an established London estate agency</p>
<div class="logo-tile kfh"><img src="/assets/img/logo-kfh.jpg" alt="Kinleigh Folkard &amp; Hayward (KFH)" loading="lazy"></div>
{facts([("Sector","Property &amp; estate agency"),("Location","London"),("Approved contractor since","October 2022"),("Relationship","Ongoing approved contractor")])}
<h3>Building trusted industry partnerships</h3><p>Five Star Cleaners established a relationship with Kinleigh Folkard &amp; Hayward during the early stages of our business journey, becoming an approved cleaning contractor in October 2022. Our relationship with KFH represents an important milestone in the development of Five Star Cleaners and reflects our ability to establish professional working relationships with recognised organisations within London&rsquo;s property sector.</p>
<h3>Our approach</h3><p>Established estate agencies require contractors who can operate professionally, communicate effectively and respond to changing property requirements. Our approach is built around reliability, flexibility, quality service delivery and accountability.</p>
<h3>A commitment to long-term relationships</h3><p>Our ongoing approved contractor relationship with KFH forms part of our growing network of estate agency and property management partnerships across London. Our ambition is to become the cleaning partner of choice for organisations seeking a dependable, professional and responsive service provider.</p>
<p><a class="btn btn-gold" href="/sectors/property">Discover how we can support your property portfolio</a></p></article>
</div></section>
<section class="sec alt"><div class="wrap"><p class="kicker">Reviews</p><h2>Verified customer reviews</h2>{review_cards()}</div></section>{cta_band()}'''
page("/case-studies", "Case Studies", "Commercial cleaning case studies: God's Grace Day Care Nursery, Alex & Matteo Estate Agents and Kinleigh Folkard & Hayward.", cs)

# ABOUT
about = phero("About Five Star Cleaners", "More than a cleaning company. Your trusted cleaning partner.", "team-meeting", '<a href="/">Home</a> / About us') + f'''
<section class="sec"><div class="wrap two"><div><h2>Who we are</h2><p>Five Star Cleaners (FSC Cleaning &amp; Facilities) provides tailored professional cleaning solutions to businesses, educational establishments, estate agents, property managers and residential clients across London. We combine experienced cleaning professionals, structured operational management, quality assurance and a customer-focused approach to deliver reliable and consistent services.</p><p>Our business is built on long-term relationships, accountability and a commitment to maintaining high standards. We help create healthier environments, protect professional reputations and support the communities we serve.</p>
<h3>Our People and Community</h3><figure class="people"><img src="/assets/img/dwp-event.jpg" alt="Two members of the FSC team at a Department for Work and Pensions community event, standing beside a Find a job service banner" loading="lazy" width="1400" height="1120"><figcaption>At a Department for Work and Pensions community event, we met with Jobcentre staff to discuss our recruitment needs and how they could help us connect with local candidates suited to cleaning roles at FSC.</figcaption></figure>
<h3>Local expertise. Professional delivery.</h3><p>With an established operational presence across South East London, we are well positioned to support local businesses, educational establishments and property professionals. Local cleaning teams are supported by management personnel, supervisors and relief cleaning resources, helping maintain service continuity and respond to changing requirements. Our typical response time for urgent or additional local cleaning requests is within 24 hours, subject to availability and the nature of the requirement.</p></div>
<aside class="panel"><h3>Our mission</h3><p>To deliver exceptional, reliable and responsible cleaning solutions that create cleaner, safer and healthier environments for the organisations and communities we serve.</p><h3>Our vision</h3><p>To become a leading and trusted provider of professional cleaning and facilities support services across the United Kingdom, recognised for operational excellence, innovation, sustainability and long-term client partnerships.</p></aside></div></section>
<section class="sec alt"><div class="wrap"><p class="kicker">Our values</p><h2>What we stand for</h2><div class="chips">{"".join(f"<span class='chip'>{v}</span>" for v in ["Excellence","Integrity","Reliability","Care","Innovation","Sustainability","Partnership"])}</div></div></section>
<section class="sec"><div class="wrap"><p class="kicker">At a glance</p><h2>Our scale and credentials</h2>{stats()}{creds()}</div></section>
<section class="sec alt"><div class="wrap"><p class="kicker">Our clients</p><h2>Trusted by businesses across London</h2>{cs_cards()}</div></section>
<section class="sec"><div class="wrap"><p class="kicker">Reviews</p><h2>Customer reviews</h2>{review_cards(REVIEWS[:3])}</div></section>{cta_band()}'''
page("/about-us", "About Us", "About Five Star Cleaners: your trusted cleaning partner for London businesses, nurseries, estate agents and property managers.", about)

# QUALITY
q = phero("Quality &amp; compliance", "Quality you can measure. Service you can trust.", "supervisor", '<a href="/">Home</a> / Quality &amp; compliance') + f'''
<section class="sec"><div class="wrap"><p class="kicker">Compliance</p><h2>A compliance-first approach</h2><p class="lead2">We work with customers to understand their site requirements and agree safe working arrangements before cleaning begins.</p><div class="cards c4">
<article class="card"><h3>COSHH</h3><p>Safe use, dilution and storage of cleaning products, supported by risk assessments and staff training.</p></article>
<article class="card"><h3>RAMS</h3><p>Suitable risk assessments and method statements for relevant tasks and sites.</p></article>
<article class="card"><h3>Health and safety</h3><p>Working practices aligned with relevant UK health and safety duties and HSE guidance.</p></article>
<article class="card"><h3>Sensitive environments</h3><p>Site-specific safeguarding, access, vetting and hygiene arrangements.</p></article></div></div></section>
<section class="sec alt"><div class="wrap narrow"><p class="kicker">Quality assurance</p><h2>Quality you can measure. Service you can trust.</h2><p>Customer satisfaction is central to our approach. We use customer feedback, structured cleaning schedules, supervisory oversight and quality monitoring to understand our performance and identify opportunities for continuous improvement.</p><p>Our surveys assess cleaning quality, consistency, reliability, professionalism, communication, issue resolution and value for money. Exceptional service means listening to our clients, responding to their needs and continually improving the service we provide.</p></div></section>
<section class="sec"><div class="wrap"><p class="kicker">Credentials</p><h2>Our credentials</h2>{creds()}<p class="small center">Insurance cover limits and further accreditations are provided on request during contract discussions.</p><p class="center"><a class="btn btn-navy" href="/sustainability">Sustainability &amp; technology</a></p></div></section>
<section class="sec alt"><div class="wrap"><p class="kicker">Why us</p><h2>Why choose Five Star Cleaners?</h2>{whygrid()}</div></section>{cta_band()}'''
page("/quality-compliance", "Quality & Compliance", "COSHH, RAMS, health and safety and customer feedback: how Five Star Cleaners delivers safe, measurable, compliant cleaning.", q)

# SUSTAINABILITY
sus = phero("Cleaning responsibly. Protecting our environment.", "Sustainable commercial cleaning services in London.", "fleet", '<a href="/">Home</a> / Sustainability') + f'''
<section class="sec"><div class="wrap two"><div><h2>Responsible cleaning</h2><p>We recognise our responsibility to minimise the environmental impact of cleaning whilst maintaining effective standards of cleanliness and hygiene. We incorporate environmentally conscious products, including the Diversey SURE range, where appropriate.</p><h3>Our priorities include</h3><ul class="ticks"><li>Plant-based and biodegradable formulations</li><li>Fragrance-free and low-VOC products where practicable</li><li>Recognised environmental certifications where available</li><li>Concentrated solutions and controlled dosing</li><li>Refillable containers and recycled packaging</li><li>Reusable microfibre technology</li></ul><p>We continually review our practices to identify opportunities to reduce environmental impact.</p>
<h2 style="margin-top:1.4em">Technology-driven cleaning. Human-centred service.</h2><p>Five Star Cleaners combines professional cleaning expertise with digital operational management to deliver a structured, accountable and responsive service. Our centralised management systems support digital schedules, operative allocation, workload management, job completion monitoring, operational communication and management oversight. By integrating technology into our operations, we aim to improve consistency and accountability across multiple locations.</p></div>
<aside class="panel"><h3>Talk to us</h3><p>Discuss how we can support your sustainability and reporting requirements.</p><a class="btn btn-gold" href="/contact?type=quote">Request a quote</a></aside></div></section>{cta_band()}'''
page("/sustainability", "Sustainable Commercial Cleaning Services London", "Environmentally conscious cleaning and technology-driven service management from Five Star Cleaners, London.", sus, active="/quality-compliance")

# CONTACT
ct = f'''<section class="page-hero"><div class="wrap"><p class="crumbs"><a href="/">Home</a> / Contact</p><h1>Speak to our team</h1><p class="lead">Request a proposal or arrange a site survey. Tell us about your premises and we will come back with a clear proposal.</p></div></section>
<section class="sec"><div class="wrap two"><form class="form" data-subject="Website enquiry" id="enq"><h2>Enquiries</h2><input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<div class="row"><label>Enquiry type<select name="Enquiry type" id="f-type"><option value="quote">Request a proposal</option><option value="survey">Arrange a site survey</option><option value="speak">Speak to our team</option></select></label><label>Sector<select name="Sector" id="f-sector"><option value="">Select…</option>{"".join(f'<option value="{k}">{re.sub("&amp;","&",v["t"])}</option>' for k,v in SECTORS.items())}<option value="other">Other</option></select></label></div>
<label>Service required<select name="Service" id="f-service"><option value="">Select…</option>{"".join(f'<option value="{k}">{v["t"]}</option>' for k,v in SERVICES.items())}</select></label>
<div class="row"><label>Your name<input name="Name" required autocomplete="name"></label><label>Organisation<input name="Organisation" required autocomplete="organization"></label></div>
<div class="row"><label>Email<input name="Email" type="email" required autocomplete="email"></label><label>Phone<input name="Phone" type="tel" autocomplete="tel"></label></div>
<div class="row"><label>Premises postcode<input name="Postcode" autocomplete="postal-code"></label><label>Approx. floor area / sites<input name="Size" placeholder="e.g. 1,500 m², 3 sites"></label></div>
<label>Operating hours &amp; preferred cleaning times<input name="Hours" placeholder="e.g. Mon–Fri, cleaning after 6pm"></label>
<label>Tell us about your requirements<textarea name="Details" rows="5"></textarea></label>
<button class="btn btn-gold" type="submit">Send enquiry</button><p class="small form-note">We will reply as soon as we can. Prefer to talk? Call <a href="tel:{CFG["phone"].replace(" ","")}">{CFG["phone"]}</a> or email <a href="mailto:{CFG["email"]}">{CFG["email"]}</a>. Looking for a home clean? <a href="/residential-cleaning#book">Use the residential booking form</a>.</p></form>
<aside class="panel"><h3>Contact details</h3><p><strong>Telephone</strong><br><a href="tel:{CFG["phone"].replace(" ","")}">{CFG["phone"]}</a></p><p><strong>Email</strong><br><a href="mailto:{CFG["email"]}">{CFG["email"]}</a></p><p><strong>Address</strong><br>{CFG["address_html"]}</p><p><strong>Service area</strong><br>{CFG["areas"]}. Contact us to discuss your premises and local team availability.</p><p><strong>Reviews</strong><br><a href="{TP_URL}" target="_blank" rel="noopener">Read our Trustpilot reviews</a></p><img src="/assets/img/van.jpg" alt="" class="rounded" loading="lazy" width="400" height="533" style="max-height:240px;object-fit:cover;width:100%;box-shadow:none"></aside></div></section>'''
page("/contact", "Contact", "Request a proposal, arrange a site survey or speak to the Five Star Cleaners team in London. Tel 020 8064 3560.", ct)

# 404
os.makedirs(OUT, exist_ok=True)
nf = f'<section class="page-hero"><div class="wrap"><h1>Page not found</h1><p class="lead">Sorry, we could not find that page.</p><a class="btn btn-gold" href="/">Back to home</a></div></section>'
page("/404", "Page not found", "Page not found", nf)

# sitemap
urls = ["/"] + [p for _, p in NAV[1:]] + [f"/services/{k}" for k in SERVICES] + [f"/sectors/{k}" for k in SECTORS] + ["/sustainability"]
open(os.path.join(OUT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f'<url><loc>{CFG["site_url"]}{u if u!="/" else ""}</loc></url>' for u in urls) + "</urlset>")
open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {CFG['site_url']}/sitemap.xml\n")
print("pages built")
