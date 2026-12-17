#!/usr/bin/env python3
"""Generates the sector pages (sectors/*.html), project pages (projects/*.html)
and the projects directory (projects/index.html).

Edit SECTORS / PROJECTS below, then run:   python3 tools/build_pages.py
"""
import html, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
E = html.escape

FB_URL = "https://www.facebook.com/share/1EkquEVNN4/?mibextid=wwXIfr"
FB_SVG = '''<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor" aria-hidden="true"><path d="M13.5 22v-8.2h2.8l.5-3.3h-3.3V8.4c0-.9.4-1.7 1.8-1.7h1.6V3.8c-.3 0-1.3-.2-2.4-.2-2.5 0-4.1 1.5-4.1 4.2v2.7H7.2v3.3h2.7V22h3.6z"/></svg>'''
PHONE_TXT, PHONE_TEL = "(+267) 395 0387", "+2673950387"

SRC = {
    "WP":    ("Weekend Post: BETP shifts focus from planning to delivery", "https://weekendpost.co.bw/betp-shifts-focus-from-planning-to-delivery/"),
    "PEM":   ("PEMANDU Associates: 6 lessons from Botswana's next economic chapter", "https://pemandu.org/insight/6-lessons-from-botswanas-next-economic-chapter/"),
    "NGAMI": ("The Ngami Times: BETP enters execution stage", "https://www.ngamitimes.co.bw/betp-enters-execution-stage/"),
    "PARL":  ("VP and Minister of Finance, BETP statement to Parliament (6 Nov 2025)", "https://www.parliament.gov.bw/documents/STATEMENT---BETP-Parliamentary-Presentation-Speech-by-VP-Ten-F-25-11-06-102625_11_09_45_02_08_2026.pdf"),
    "GAZ":   ("The Gazette: Gaolathe sets out transformation plan", "https://www.thegazette.news/business-2/gaolathe-sets-out-transformation-plan"),
    "NEWS":  ("News Ghana: Botswana unveils 186-project plan", "https://www.newsghana.com.gh/botswana-unveils-186-project-plan-to-double-economy-by-2036/"),
    "YO":    ("BETP Year One infographic", None),
}

# ----------------------------------------------------------------- sectors
SECTORS = [
 dict(slug="tourism", name="Tourism", group="Economic", photo="sectors/tourism.jpg", pos="center 40%",
  lead="Growing a world-class, high-value tourism offer that spreads opportunity to more communities.",
  about=["Tourism is one of the six economic sectors at the centre of the BETP. The aim is a higher-value, more diverse offer, with the benefits shared across regions and not only in the established destinations.",
         "The projects profiled here range from a remote eco-safari lodge to a pipeline of tourism developments around three of the country's dams."],
  slides=[9]),
 dict(slug="agriculture", name="Agriculture", group="Economic", photo="sectors/agriculture.jpg", pos="center 55%",
  lead="Agro-processing, food security and the reforms that unlock finance and markets for farmers.",
  about=["The BETP agriculture portfolio covers 26 projects across crop and livestock production, agro-processing, cold-chain logistics and market access.",
         "Reforms are part of the plan too, including warehouse receipts legislation so that stored produce can be used to unlock finance."],
  count="26", slides=[7, 8]),
 dict(slug="manufacturing", name="Manufacturing", group="Economic", photo="sectors/manufacturing.jpg", pos="center 50%",
  lead="Positioning Botswana as a regional manufacturing centre, from battery metals to medical supplies.",
  about=["The manufacturing portfolio has 22 projects across assembly-based manufacturing, resource-based heavy industry, clean technologies and precision manufacturing.",
         "Flagship opportunities named by the Vice President include a battery metals refinery, IV fluids manufacturing and clean mobility vehicle assembly."],
  count="22", slides=[6]),
 dict(slug="financial-services", name="Financial Services and Digitalisation", group="Economic", photo="sectors/financial-services.jpg", pos="center 40%",
  lead="Deepening financial inclusion and building a digitally enabled, export-driven economy.",
  about=["This lab produced a mapping of the national digital landscape and a set of reforms that are already live: a later clearing window, a low-cost basic bank account, simpler customer due diligence and higher mobile money limits.",
         "Unlike most sectors, many of the items below are delivered reforms rather than construction projects."],
  slides=[2, 3, 4, 5]),
 dict(slug="energy", name="Energy", group="Economic", photo="sectors/energy.jpg", pos="center 50%",
  lead="Scaling reliable generation, diversifying the energy mix and strengthening the grid.",
  about=["The BETP has identified legislative reform for this sector, including a new Energy Act to create a framework for a renewable energy market."],
  slides=[]),
 dict(slug="mining", name="Mining", group="Economic", photo="sectors/mining.jpg", pos="center 50%",
  lead="Capturing more value from Botswana's mineral resources.",
  about=["Mining is one of the BETP's economic sectors, with the aim of capturing more value from Botswana's mineral resources, including through processing and manufacturing at home.",
         "Detailed sector information and project profiles will be published here as they are confirmed."],
  slides=[]),
 dict(slug="infrastructure", name="Infrastructure", group="Economic", photo="sectors/infrastructure.jpg", pos="center 45%",
  lead="The roads, rail, airports and serviced land that every other sector depends on.",
  about=["Infrastructure underpins the rest of the programme. Alongside the projects below, the Land Labs have been working through land roadblocks on 18 projects across tourism, education, infrastructure, energy and agriculture."],
  slides=[6]),
 dict(slug="healthcare", name="Healthcare", group="Social", photo="sectors/healthcare.jpg", pos="center 40%",
  lead="A healthier population and a stronger local health industry.",
  about=["Healthcare is one of three social sectors in the BETP. The work combines new specialist capacity, local medical supply manufacturing and a hard look at the condition of existing public facilities."],
  slides=[11]),
 dict(slug="education", name="Education", group="Social", photo=None, pos="center",
  lead="Building the skills that transformation projects need to succeed.",
  about=["Skills are one of the enablers the whole programme relies on. Education projects focus on tertiary capacity and on digital and AI skills for public servants and young people."],
  slides=[10]),
 dict(slug="social-protection", name="Social Protection", group="Social", photo="sectors/social-protection.jpg", pos="center 40%",
  lead="Making sure growth reaches every Motswana, with no one left behind.",
  about=["Social protection work aims to make support reach the people who need it, through better data, joined-up systems and the inclusion of communities that have been left out of economic life."],
  slides=[12, 13]),
]

import json
_DOC = json.loads((ROOT / "tools" / "sector_about.json").read_text(encoding="utf-8"))
for _s in SECTORS:   # sector "About" text comes from the BETP website information document
    _d = _DOC.get(_s["slug"])
    if _d and _d["paras"]:
        _s["about"] = _d["paras"][: _d["split"]] if _d["split"] else _d["paras"]
        _s["overview"] = _d["paras"][_d["split"]:] if _d["split"] else []

# ---------------------------------------------------------------- projects
def P(slug, sector, name, loc, stage, summary, body, facts, src, photo=None, type_="Project"):
    return dict(slug=slug, sector=sector, name=name, loc=loc, stage=stage, summary=summary,
                body=body, facts=facts, src=src, photo=photo, type=type_)

PROJECTS = [
 # Tourism
 P("xinii-resort","tourism","Xinii Resort","Mababe","In progress",
   "A 26-unit eco-safari lodge and wellness retreat.",
   ["Xinii Resort is a planned 26-unit eco-safari lodge and wellness retreat in Mababe.",
    "The project was one of three whose land issues were resolved through the BETP Land Labs, and land-use approvals have been secured. It is now progressing toward implementation, although regulatory and pre-construction hurdles remain."],
   [("Location","Mababe"),("Scale","26 units"),("Land","Land-use approvals secured")],["WP","PEM"]),
 P("dam-tourism-pipeline","tourism","Shashe, Thune and Letsibogo Dams Tourism Pipeline","North East and Central regions","Unlocking",
   "A pipeline of tourism developments around three dams, valued at up to P1 billion.",
   ["This is not a single project but a pipeline of tourism developments around the Shashe, Thune and Letsibogo dams.",
    "Lease and tenure issues are being resolved between ministries, and clearing them could revive the pipeline. The Year One review reports that, after four years of delays, the dam tourism project across the three dams is kicking off."],
   [("Location","North East and Central regions"),("Pipeline value","Up to P1 billion"),("Delay resolved","4 years")],["WP","YO"]),
 # Agriculture
 P("chilli-export","agriculture","First BETP Chilli Export Consignment","Francistown and Gaborone","In progress",
   "The first BETP project export consignment, scheduled for January 2027.",
   ["Smallholder farmers get a route to market when their produce is aggregated and sold together. The first chilli export consignment from a BETP project is scheduled for January 2027.",
    "Aggregator horticulture markets are in progress, led by CEDA in Francistown and Gaborone."],
   [("Milestone","First export consignment"),("Scheduled","January 2027"),("Led by","CEDA (aggregator markets)")],["YO"]),
 P("hemp-industry","agriculture","Hemp Industry Development","Botswana","In progress",
   "Three private sector projects hold provisional licences to build a hemp industry.",
   ["Botswana is exploring new agricultural ventures. Three private sector projects have been given provisional licences to build the hemp industry in the country."],
   [("Licences","3 provisional licences"),("Led by","Private sector")],["YO"]),
 P("pandamatenga-hub","agriculture","Pandamatenga SEZ and Agro-industrial Hub","Pandamatenga, Chobe region","In progress",
   "A grain dryer and agro-processing hub in Botswana's main grain-growing area.",
   ["The Pandamatenga Special Economic Zone and agro-industrial processing hub is under development in the Chobe region.",
    "It includes a P63 million grain dryer and related facilities."],
   [("Location","Pandamatenga, Chobe region"),("Investment","P63 million (grain dryer and related facilities)")],["PEM"]),
 # Manufacturing
 P("sskia-sez-east","manufacturing","SSKIA Special Economic Zone (East)","Sir Seretse Khama International Airport, Gaborone","In progress",
   "Serviced land and advanced factory units, with 82 land titles unlocked after a seven-year delay.",
   ["The Sir Seretse Khama International Airport (SSKIA) Special Economic Zone has seen land servicing and four advanced factory units, with P714 million invested.",
    "At SSKIA SEZ East, 82 land titles were unlocked, resolving a seven-year delay. Titles have been transferred and the first investor leases signed, including one with a pharmaceutical manufacturer."],
   [("Location","SSKIA, Gaborone"),("Investment so far","P714 million"),("Land titles unlocked","82"),("Delay resolved","7 years")],["PEM","WP","YO"]),
 P("dairy-processing-hub","manufacturing","Botswana Dairy Processing Hub","Selebi-Phikwe","In progress",
   "A dairy processing hub for import substitution, led by Mikel Investments.",
   ["Botswana consumes about 65 million litres of milk a year but produces around eight million. The Botswana Dairy Processing Hub in Selebi-Phikwe is intended to close part of that gap through import substitution.",
    "Land title, environmental clearance and warehouse design have been approved. The funding package has not yet been finalised."],
   [("Location","Selebi-Phikwe"),("Led by","Mikel Investments"),("Purpose","Import substitution"),("Next step","Funding package")],["WP"],photo="photos/cattle.jpg"),
 P("battery-metals-refinery","manufacturing","Battery Metals Refinery","To be confirmed","Pipeline",
   "A flagship manufacturing opportunity in the BETP pipeline.",
   ["A battery metals refinery is one of the flagship manufacturing opportunities named by the Vice President and Minister of Finance as part of positioning Botswana as a regional manufacturing centre.",
    "Detailed project information will be published here as it is confirmed by the BETP Secretariat."],
   [("Status","Pipeline opportunity")],["PARL"]),
 P("iv-fluids-manufacturing","manufacturing","IV Fluids Manufacturing","To be confirmed","Pipeline",
   "Local manufacture of intravenous fluids for the health system.",
   ["IV fluids manufacturing is one of the flagship opportunities named in the BETP presentation to Parliament, linking the manufacturing and healthcare sectors.",
    "Detailed project information will be published here as it is confirmed by the BETP Secretariat."],
   [("Status","Pipeline opportunity")],["PARL"]),
 P("clean-mobility-assembly","manufacturing","Clean Mobility Vehicle Assembly","To be confirmed","Pipeline",
   "Assembly of clean mobility vehicles in Botswana.",
   ["Clean mobility vehicle assembly is one of the flagship opportunities named in the BETP presentation to Parliament.",
    "Detailed project information will be published here as it is confirmed by the BETP Secretariat."],
   [("Status","Pipeline opportunity")],["PARL"]),
 # Financial services
 P("extended-clearing-window","financial-services","Extended 5PM Clearing Window","National","Delivered",
   "Bank transfers now clear up to 5PM instead of 3PM. P66.9 billion has moved through the window.",
   ["Bank account transfers are now cleared up to 5PM, instead of the previous 3PM cutoff. The window opened on 1 February.",
    "From February to October, P66.9 billion moved through the extended window."],
   [("Opened","1 February"),("Value cleared","P66.9 billion (Feb to Oct)"),("Cutoff","5PM, previously 3PM")],["YO","WP"],type_="Reform"),
 P("basic-bank-account","financial-services","P50 Basic Bank Account","National","Delivered",
   "A basic bank account for P50, with zero maintenance fees, across 10 commercial banks.",
   ["A basic bank account can now be opened for P50 and is available across 10 commercial banks.",
    "It comes with three free withdrawals per month and zero maintenance fees."],
   [("Opening amount","P50"),("Banks","10 commercial banks"),("Free withdrawals","3 per month"),("Maintenance fees","Zero")],["YO"],type_="Reform"),
 P("simplified-kyc","financial-services","Simplified KYC","National","Delivered",
   "An Omang is all you need to open a bank account.",
   ["Simplified Due Diligence guidelines have been introduced so that it takes less to be included in the financial system. An Omang is all you need to open a bank account."],
   [("Requirement","Omang"),("Guidelines","Simplified Due Diligence")],["YO","WP"],type_="Reform"),
 P("digital-payments","financial-services","Digital Payments and Mobile Money","National","Delivered",
   "Higher mobile money limits and easier merchant onboarding for small businesses.",
   ["The daily mobile money limit has been raised to P25,000, up from P15,000.",
    "Small businesses only need an ID and a mobile number to become a digital payment merchant."],
   [("Daily limit","P25,000 (was P15,000)"),("Merchant onboarding","ID and mobile number")],["YO"],type_="Reform"),
 P("regulatory-sandbox","financial-services","Bank of Botswana Regulatory Sandbox","National","Operating",
   "A regulatory sandbox for fintech, which received 50 applications in its first intake.",
   ["The Bank of Botswana's regulatory sandbox was launched in December 2025 to let fintech innovators test products under supervision.",
    "Its first intake received 50 applications."],
   [("Launched","December 2025"),("First intake","50 applications")],["WP"],type_="Initiative"),
 # Energy (NuCarbon) and water (Glen Valley, listed under Infrastructure)
 P("nucarbon-pyrolysis","energy","NuCarbon Containerised Pyrolysis Project","To be confirmed","In progress",
   "Converting biomass, plastic and rubber waste into biochar, bio-oil and synthesis gas.",
   ["NuCarbon's containerised pyrolysis project converts biomass, plastic and rubber waste into biochar, bio-oil and synthesis gas.",
    "Feasibility studies are done and a proof of concept has been launched. Regulatory approvals, capital raising, feedstock and offtake agreements are in progress, and commercial production is still ahead."],
   [("Technology","Containerised pyrolysis"),("Outputs","Biochar, bio-oil, synthesis gas"),("Stage","Proof of concept launched")],["WP"]),
 P("glen-valley-wastewater","infrastructure","Glen Valley Wastewater Plant Redevelopment","Glen Valley, Gaborone","In progress",
   "Redevelopment of the Glen Valley wastewater plant.",
   ["The Glen Valley wastewater plant redevelopment is one of the BETP projects reported to be showing early signs of momentum.",
    "Detailed project information will be published here as it is confirmed by the BETP Secretariat."],
   [("Location","Glen Valley"),("Status","Early momentum reported")],["NGAMI","PEM"]),
 # Infrastructure
 P("railways-rehabilitation","infrastructure","Botswana Railways Main Line Rehabilitation","National rail network","In progress",
   "Rehabilitation of the Botswana Railways main line.",
   ["The rehabilitation of the Botswana Railways main line is one of the BETP projects reported to be showing early signs of momentum.",
    "Detailed project information will be published here as it is confirmed by the BETP Secretariat."],
   [("Asset","Botswana Railways main line"),("Status","Early momentum reported")],["NGAMI","PEM"]),
 P("maun-airport-expansion","infrastructure","Maun Airport Expansion","Maun","In progress",
   "Expansion of Maun Airport, the gateway to the Okavango Delta.",
   ["The expansion of Maun Airport is one of the BETP projects reported to be showing early signs of momentum.",
    "Detailed project information will be published here as it is confirmed by the BETP Secretariat."],
   [("Location","Maun"),("Status","Early momentum reported")],["NGAMI","PEM"]),
 # Healthcare
 P("temco-hospital","healthcare","TEMCO Hospital","To be confirmed","In progress",
   "A specialist hospital project reported to be showing early momentum.",
   ["TEMCO Hospital is one of the BETP projects reported to be showing early signs of momentum.",
    "Detailed project information will be published here as it is confirmed by the BETP Secretariat."],
   [("Type","Specialist hospital"),("Status","Early momentum reported")],["NGAMI"]),
 P("nuclear-medicine-centre","healthcare","Centre for Nuclear Medicine and Theragnostics","To be confirmed","In progress",
   "A specialist centre for nuclear medicine and theragnostics.",
   ["The Centre for Nuclear Medicine and Theragnostics is one of the BETP projects reported to be showing early signs of momentum.",
    "Detailed project information will be published here as it is confirmed by the BETP Secretariat."],
   [("Type","Specialist medical centre"),("Status","Early momentum reported")],["NGAMI"]),
 P("health-facility-assessment","healthcare","Health Infrastructure Assessment","National","Delivered",
   "33 health facilities assessed to determine refurbishment needs and costing.",
   ["33 health facilities have been assessed to determine what refurbishment they need and what it will cost.",
    "Sefhare Hospital's operating theatre has reopened after more than a decade closed."],
   [("Facilities assessed","33"),("Milestone","Sefhare theatre reopened")],["YO"],type_="Initiative"),
 # Education
 P("boitekanelo-college","education","Boitekanelo College","To be confirmed","In progress",
   "A tertiary education project whose land issues were resolved through the Land Labs.",
   ["Boitekanelo College was one of three projects whose land issues were resolved through the BETP Land Labs, together with SSKIA SEZ East and Xinii Resort.",
    "Detailed project information will be published here as it is confirmed by the BETP Secretariat."],
   [("Land","Land issues resolved")],["WP"]),
 P("alx-ai-training","education","AI and Digital Literacy Training with ALX","National","In progress",
   "12,000 people to receive AI and digital literacy training over five years.",
   ["The BETP is operationalising an MOU with ALX to give 12,000 people AI and digital literacy training over five years.",
    "That is 2,000 public servants and 10,000 young people."],
   [("People trained","12,000 over 5 years"),("Public servants","2,000"),("Youth","10,000"),("Partner","ALX")],["YO"],type_="Initiative"),
 # Social protection
 P("integrated-beneficiary-registry","social-protection","Integrated Beneficiary Registry","National","In progress",
   "One beneficiary record per citizen, linked to your Omang.",
   ["The Integrated Beneficiary Registry makes sure no Motswana who needs help is left behind.",
    "It replaces scattered records with one seamless system, so that social protection funds can be allocated better."],
   [("Record","One per citizen"),("Linked to","Omang")],["YO"],type_="Initiative"),
 P("khoe-na-empowerment","social-protection","Khoe-Na Empowerment Programme","31 districts","In progress",
   "Restoring economic rights and dignity for the Khoe-Na Community.",
   ["The Khoe-Na Empowerment Programme has been established. 50 community ambassadors from 31 districts have been trained in the Sustainable Livelihoods Approach, with six national representatives.",
    "For the first time, the Ministry of Local Government and Traditional Affairs (MLGTA) has appointed a Khoe-Na representative and desk officer."],
   [("Ambassadors trained","50"),("Districts","31"),("National representatives","6")],["YO"],type_="Initiative"),
]

SLUG = {s["slug"]: s for s in SECTORS}
YO_TITLES = {2:"Extending the business day",3:"Zero monthly fees",4:"Simplified KYC",5:"Digital payments",6:"Land processing",
             7:"Smallholder farming",8:"New agricultural ventures",9:"Dam tourism",10:"AI ready",11:"Health infrastructure",
             12:"One record per citizen",13:"Khoe-Na Community"}

def stage_cls(s):
    return {"Delivered":"delivered","Operating":"delivered","In progress":"progress"}.get(s, "pipeline")

# --------------------------------------------------------------- templates
def head(title, desc, pre, body="subpage", full_title=False):
    ttl = E(title) if full_title else f"{E(title)} | BETP"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{ttl}</title>
  <meta name="description" content="{E(desc)}" />
  <meta name="theme-color" content="#0B2545" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="{pre}css/styles.css" />
</head>
<body class="{body}">
"""

SEARCH_HTML = """<div class="hsearch" id="hsearch" role="search">
        <input type="search" class="hsearch__input" id="searchInput" placeholder="Search the website" aria-label="Search the website" autocomplete="off" />
        <button type="button" class="search-btn" id="searchBtn" aria-label="Search the website" aria-expanded="false" title="Search (press /)"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><g class="si-search"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></g><g class="si-close"><path d="M6 6l12 12M18 6 6 18"/></g></svg></button>
        <div class="hs-results" id="searchResults" hidden></div>
      </div>"""

def header(pre, current=""):
    def a(href, label, key):
        cur = ' class="is-current"' if key == current else ""
        return f'<a href="{pre}{href}"{cur}>{label}</a>'
    return f"""  <div class="topbar">
    <div class="container topbar__inner">
      <div class="topbar__links"><a class="tb-ic" href="mailto:betpsecretariat@gov.bw"><span>betpsecretariat@gov.bw</span></a><a class="tb-ic" href="tel:{PHONE_TEL}"><span>{PHONE_TXT}</span></a><a class="fb-link" href="{FB_URL}" target="_blank" rel="noopener" aria-label="BETP on Facebook">{FB_SVG}</a></div>
    </div>
  </div>
  <header class="header" id="header">
    <div class="container header__inner">
      <a href="{pre}index.html" class="brand" aria-label="BETP home"><span class="brand__mark">BETP</span><span class="brand__text">Botswana Economic<br />Transformation Programme</span></a>
      <nav class="nav" id="nav" aria-label="Main">
        {a("index.html","Home","home")}
        <div class="nav__dd"><button type="button" class="nav__dd-btn" aria-expanded="false" aria-haspopup="true">About</button>
          <div class="nav__menu">
            {a("about.html","Our True North","about")}
            {a("year-one.html","Year One","yo")}
            {a("engage.html","Engage","engage")}
          </div></div>
        {a("sectors/index.html","Sectors","sectors")}
        {a("projects/index.html","Projects","projects")}
        <div class="nav__dd"><button type="button" class="nav__dd-btn" aria-expanded="false" aria-haspopup="true">Media</button>
          <div class="nav__menu">
            {a("index.html#news","News","news")}
            {a("engage.html","The BETP Conversations","conv")}
            {a("engage.html","PUO outreach","puo")}
            <a href="#contact">Media enquiries</a>
          </div></div>
        <div class="nav__dd"><button type="button" class="nav__dd-btn" aria-expanded="false" aria-haspopup="true">Resources</button>
          <div class="nav__menu">
            {a("mid-year-review.html","Mid-Year Review 2026","review")}
            {a("faq.html","FAQs","faq")}
            {a("financier-form.html","Financier Information Form","form")}
          </div></div>
        <a href="{pre}financier-form.html" class="btn btn--gold btn--sm">Invest with us</a>
      </nav>
      {SEARCH_HTML}
      <button class="nav-toggle" id="navToggle" aria-label="Open menu" aria-expanded="false"><span></span><span></span><span></span></button>
    </div>
  </header>
"""

FI = {
 "pin": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
 "phone": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>',
 "mail": '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.5" y="4.5" width="19" height="15" rx="2.5"/><path d="m3 7 9 6.5L21 7"/></svg>',
}

def footer(pre, js="page", extra=""):
    return f"""  <footer class="footer" id="contact">
    <div class="container footer__grid">
      <div class="footer__brand">
        <a href="{pre}index.html" class="brand brand--light"><span class="brand__mark">BETP</span><span class="brand__text">Botswana Economic<br />Transformation Programme</span></a>
        <p class="footer__about">Translating national priorities into executable, high-impact investments for a diversified, resilient and prosperous Botswana.</p>
        <a class="footer__fb" href="{FB_URL}" target="_blank" rel="noopener" aria-label="BETP on Facebook">{FB_SVG}<span>Follow us on Facebook</span></a>
      </div>
      <div class="footer__hours"><h4>Opening Hours</h4>
        <dl><div><dt>Monday to Friday</dt><dd>08:00 - 17:00</dd></div>
        <div><dt>Weekend and Public holidays</dt><dd>Closed</dd></div></dl>
      </div>
      <div class="footer__quick"><h4>Quick Links</h4>
        <a href="{pre}about.html">About</a>
        <a href="{pre}sectors/index.html">Sectors</a>
        <a href="{pre}projects/index.html">Projects</a>
        <a href="{pre}faq.html">FAQs</a>
        <a href="{pre}financier-form.html">Financier Information Form</a>
      </div>
      <div class="footer__contactcol">
        <div class="footer__head"><h4>Contact Us</h4><button type="button" class="btn btn--gold btn--sm" data-open-contact>Send a message</button></div>
        <ul class="footer__contact">
          <li>{FI["pin"]}<span>Ministry of Finance, Government Enclave, Gaborone, Botswana</span></li>
          <li>{FI["phone"]}<a href="tel:{PHONE_TEL}">{PHONE_TXT}</a></li>
          <li>{FI["mail"]}<a href="mailto:betpsecretariat@gov.bw">betpsecretariat@gov.bw</a></li>
        </ul>
      </div>
    </div>
    <div class="footer__bottom"><div class="container footer__bottom-inner">
      <span>&copy; <span id="year"></span> Botswana Economic Transformation Programme. All rights reserved.</span>
      <a href="#top" class="to-top">Back to top &uarr;</a>
      <span class="footer__credit">Developed by - Nchidzi Anthony Mokento</span>
    </div></div>
  </footer>
  <script src="{pre}js/search-index.js"></script>
  <script src="{pre}js/search.js"></script>
  <script src="{pre}js/site.js"></script>
  <script src="{pre}js/tony.js"></script>
  <script src="{pre}js/{js}.js"></script>
{extra}</body>
</html>
"""

def hero_style(photo, pos, pre):
    if photo:
        return f"background-image:url('{pre}images/{photo}');background-position:{pos};"
    return ""

def project_card(p, pre):
    return f'''<a class="pcard" href="{pre}projects/{p["slug"]}.html" data-sector="{p["sector"]}">
          <span class="badge badge--{stage_cls(p["stage"])}">{E(p["stage"])}</span>
          <h3>{E(p["name"])}</h3>
          <p>{E(p["summary"])}</p>
          <span class="pcard__meta">{E(SLUG[p["sector"]]["name"]) if pre == "../" and "directory" in pre else E(p["loc"])}</span>
          <span class="link-arrow">View project</span>
        </a>'''

def cta(subject, pre="../"):
    return f'''    <section class="cta-band">
      <div class="container cta-band__inner">
        <div><h2>Interested in investing or partnering?</h2><p>Talk to the BETP Secretariat about project pipelines, due diligence and how to take part.</p></div>
        <div class="cta-band__btns"><a class="btn btn--gold" href="{pre}financier-form.html">Financier information form</a><a class="btn btn--ghost" href="mailto:betpsecretariat@gov.bw?subject={E(subject)}">Email the Secretariat</a></div>
      </div>
    </section>
'''

# ------------------------------------------------------------ sector page
def sector_page(s):
    pre = "../"
    projs = [p for p in PROJECTS if p["sector"] == s["slug"]]
    idx = SECTORS.index(s)
    prev_s, next_s = SECTORS[idx-1], SECTORS[(idx+1) % len(SECTORS)]
    glance = [("Group", f'{s["group"]} sector'), ("Projects profiled", str(len(projs)))]
    if s.get("count"): glance.insert(1, ("Projects in the programme", s["count"]))
    glance_html = "".join(f"<li><span>{E(k)}</span><strong>{E(v)}</strong></li>" for k, v in glance)
    paras = list(s["about"]) + list(s.get("overview", []))
    about = "".join(f'<p class="prose__lead">{E(t)}</p>' if i == 0 else f"<p>{E(t)}</p>" for i, t in enumerate(paras))
    cards = "\n        ".join(project_card(p, pre) for p in projs)
    yo = ""
    if s["slides"]:
        figs = "".join(f'<a class="yo-mini" href="{pre}images/year-one/slide-{n:02d}.jpg" target="_blank" rel="noopener"><img src="{pre}images/year-one/slide-{n:02d}.jpg" alt="Year One: {E(YO_TITLES[n])}" loading="lazy" /><span>{E(YO_TITLES[n])}</span></a>' for n in s["slides"])
        yo = f'''    <section class="section section--night">
      <div class="container">
        <div class="section__head"><p class="eyebrow">BETP Year One</p><h2>What changed in year one.</h2><p>Highlights from the Year One infographic for this sector. Select a slide to view it full size.</p></div>
        <div class="yo-minis">{figs}</div>
      </div>
    </section>
'''
    others = "".join(f'<a class="chip{" is-active" if o is s else ""}" href="{o["slug"]}.html">{E(o["name"])}</a>' for o in SECTORS)
    cls = "social" if s["group"] == "Social" else "economic"
    return (head(s["name"], s["lead"], pre) + header(pre, "sectors") + f'''
  <main id="top">
    <section class="phero phero--{cls}" style="{hero_style(s["photo"], s["pos"], pre)}">
      <div class="phero__shade"></div>
      <div class="container phero__inner">
        <nav class="crumbs" aria-label="Breadcrumb"><a href="{pre}index.html">Home</a><span>/</span><a href="{pre}sectors/index.html">Sectors</a><span>/</span><span aria-current="page">{E(s["name"])}</span></nav>
        <span class="eyebrow">{s["group"]} sector</span>
        <h1>{E(s["name"])}</h1>
        <p class="lead">{E(s["lead"])}</p>
      </div>
    </section>

    <section class="section">
      <div class="container pgrid">
        <div class="prose prose--sector">
          <p class="eyebrow eyebrow--dark">About this sector</p>
          <h2>{E(s["name"])} in the BETP</h2>
          {about}
        </div>
        <aside class="panel"><h3>At a glance</h3><ul class="glance">{glance_html}</ul></aside>
      </div>
    </section>

    <section class="section section--tint">
      <div class="container">
        <div class="section__head"><p class="eyebrow eyebrow--dark">Projects</p><h2>{E(s["name"])} projects.</h2><p>Select a project to read more about where it stands.</p></div>
        {('<div class="pcards">' + cards + '</div>') if cards else '<p class="empty-note">Project profiles for this sector will be published here as they are confirmed by the BETP Secretariat.</p>'}
      </div>
    </section>
{yo}
    <section class="section">
      <div class="container">
        <p class="eyebrow eyebrow--dark">Explore other sectors</p>
        <div class="chips">{others}</div>
        <div class="pager">
          <a href="{prev_s["slug"]}.html"><small>&larr; Previous sector</small><strong>{E(prev_s["name"])}</strong></a>
          <a href="{next_s["slug"]}.html" class="pager__next"><small>Next sector &rarr;</small><strong>{E(next_s["name"])}</strong></a>
        </div>
      </div>
    </section>
''' + cta(f'BETP enquiry: {s["name"]}') + "  </main>\n" + footer(pre))

# ----------------------------------------------------------- project page
def project_page(p):
    pre = "../"
    s = SLUG[p["sector"]]
    photo = p["photo"] or s["photo"]
    body = "".join(f"<p>{E(t)}</p>" for t in p["body"])
    facts = [("Sector", s["name"]), ("Type", p["type"]), ("Location", p["loc"]), ("Stage", p["stage"])]
    seen = {k for k, _ in facts}
    facts += [(k, v) for k, v in p["facts"] if k not in seen]
    facts_html = "".join(f"<li><span>{E(k)}</span><strong>{E(v)}</strong></li>" for k, v in facts)
    same = [q for q in PROJECTS if q["sector"] == p["sector"] and q is not p]
    more = ""
    if same:
        more = f'''    <section class="section section--tint">
      <div class="container">
        <div class="section__head"><p class="eyebrow eyebrow--dark">More in {E(s["name"])}</p><h2>Other {E(s["name"])} projects.</h2></div>
        <div class="pcards">{"".join(project_card(q, pre) for q in same)}</div>
      </div>
    </section>
'''
    cls = "social" if s["group"] == "Social" else "economic"
    return (head(p["name"], p["summary"], pre) + header(pre, "projects") + f'''
  <main id="top">
    <section class="phero phero--{cls}" style="{hero_style(photo, s["pos"], pre)}">
      <div class="phero__shade"></div>
      <div class="container phero__inner">
        <nav class="crumbs" aria-label="Breadcrumb"><a href="{pre}index.html">Home</a><span>/</span><a href="{pre}sectors/{s["slug"]}.html">{E(s["name"])}</a><span>/</span><span aria-current="page">{E(p["name"])}</span></nav>
        <span class="badge badge--{stage_cls(p["stage"])} badge--lg">{E(p["stage"])}</span>
        <h1>{E(p["name"])}</h1>
        <p class="lead">{E(p["summary"])}</p>
      </div>
    </section>

    <section class="section">
      <div class="container pgrid">
        <div class="prose">
          <p class="eyebrow eyebrow--dark">Project overview</p>
          <h2>About this {E(p["type"].lower())}</h2>
          {body}
        </div>
        <aside class="panel"><h3>Key facts</h3><ul class="glance">{facts_html}</ul>
          <a class="btn btn--navy btn--block" href="mailto:betpsecretariat@gov.bw?subject={E("BETP project enquiry: " + p["name"])}">Enquire about this project</a>
        </aside>
      </div>
    </section>
{more}''' + cta(f'BETP project enquiry: {p["name"]}') + "  </main>\n" + footer(pre))

# --------------------------------------------------------- project index
def projects_index():
    pre = "../"
    chips = '<button class="chip is-active" data-sector="all">All sectors</button>' + "".join(
        f'<button class="chip" data-sector="{s["slug"]}">{E(s["name"])}</button>' for s in SECTORS)
    cards = "\n        ".join(
        f'''<a class="pcard" href="{p["slug"]}.html" data-sector="{p["sector"]}">
          <span class="badge badge--{stage_cls(p["stage"])}">{E(p["stage"])}</span>
          <h3>{E(p["name"])}</h3>
          <p>{E(p["summary"])}</p>
          <span class="pcard__meta">{E(SLUG[p["sector"]]["name"])} &middot; {E(p["loc"])}</span>
          <span class="link-arrow">View project</span>
        </a>''' for p in PROJECTS)
    return (head("All projects", "Browse the BETP projects and initiatives by sector.", pre) + header(pre, "projects") + f'''
  <main id="top">
    <section class="phero phero--economic" style="background-image:url('{pre}images/gaborone-night.jpg');background-position:center 40%;">
      <div class="phero__shade"></div>
      <div class="container phero__inner">
        <nav class="crumbs" aria-label="Breadcrumb"><a href="{pre}index.html">Home</a><span>/</span><span aria-current="page">Projects</span></nav>
        <span class="eyebrow">Investment opportunities</span>
        <h1>BETP projects.</h1>
        <p class="lead">{len(PROJECTS)} projects, reforms and initiatives profiled so far, from a pipeline of 186 across nine sectors. More are added as details are confirmed.</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="chips" id="pfilter">{chips}</div>
        <div class="pcards" id="pgrid">
        {cards}
        </div>
      </div>
    </section>
''' + cta("BETP project pipeline request") + "  </main>\n" + footer(pre))

# ---------------------------------------------------------------- FAQ page
TAGS = {"about": "About BETP", "sec": "The Secretariat", "fin": "Financing", "own": "Project owners"}

DIAGRAM = [
 ("Regulatory Landscape", [("Legislative Reforms", "Work with Cabinet and parliament to reform legal frameworks limiting sector competitiveness."),
                          ("Regulatory Facilitation", "Escalate and solve for regulatory bottlenecks delaying project execution with relevant ministries.")]),
 ("Project Preparedness &amp; Viability", [("Business Plan Refinement", "Support project sponsors to ensure their business plans are investment-ready and demonstrate commercial viability."),
                          ("Due Diligence Support", "Guide project owners on the preparation of technical, legal and financial documentation for financing and execution.")]),
 ("Project Financing*", [("Seed Funding Facilitation", "Connect early-stage projects to funding sources to cover pre-investment development costs e.g. feasibility studies."),
                          ("Financing Facilitation", "Link bankable projects to suitable lenders and investors, and help resolve obstacles to reaching financial close.")]),
 ("Execution and Operations Facilitation", [("Land Facilitation", "Liaise with BETP project owners and land authorities on challenges faced securing land allocations."),
                          ("Offtake Facilitation", "Support BETP projects in securing offtake agreements that underpin demand and revenue certainty."),
                          ("Facility Facilitation", "Link BETP projects to existing industrial space and shared infrastructure so operations can start sooner."),
                          ("Equipment Facilitation", "Help BETP projects access required machinery and equipment, including through supplier links and import facilitation.")]),
]

def diagram_html():
    cols = ""
    for i, (stage, items) in enumerate(DIAGRAM):
        cards = "".join(f'<div class="fd__card"><h4>{t}</h4><p>{d}</p></div>' for t, d in items)
        cols += f'<div class="fd__col fd__col--{i+1}"><div class="fd__stage">{stage}</div><div class="fd__cards">{cards}</div></div>'
    return f'''<figure class="fd"><figcaption>BETP drives delivery by facilitating access to the regulatory, financial and operational enablers that private sector projects need</figcaption>
<div class="fd__row">{cols}</div>
<p class="fd__note">*Note: BETP does not directly finance investment projects.</p></figure>'''

def L(items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"

FAQS = [
 ("about", "What is the Botswana Economic Transformation Programme (BETP)?",
  "<p>The BETP is a Government programme to accelerate economic diversification and transformation. It provides facilitation support and implementation tracking for select public and private sector projects.</p><p>It translates national priorities into measurable, actionable, time-bound outcomes in nine key sectors: Agriculture, Manufacturing, Financial Services and Digitalisation, Infrastructure, Tourism, Energy and Mining, Education, Healthcare and Social Protection. The aim is a digitally enabled, export-led, diversified, high-income economy.</p><p>Following the BETP labs in 2025, the programme is now in its implementation phase.</p>"),
 ("about", "What is the BETP&rsquo;s role relative to the National Development Plan (NDP)?",
  "<p>NDP 12 sets the national development agenda under the National Planning Commission. The BETP sits under the Ministry of Finance and oversees a pipeline of priority projects and reforms aligned with the NDP.</p><p>About 40% of BETP projects are within the NDP, as part of the public sector pipeline. The BETP is a delivery mechanism for the ambitions of NDP 12.</p>"),
 ("sec", "Who leads the BETP and who is accountable?",
  "<p>The BETP is a national, Parliament-approved initiative reporting to the Office of the President, led by the Head of the BETP Secretariat.</p>" + L(["<strong>Project owners</strong> deliver their projects.", "<strong>The Secretariat</strong> monitors progress and facilitates the resolution of bottlenecks.", "<strong>Ministries</strong> review progress and coordinate."])),
 ("sec", "What are the core functions of the BETP Secretariat?",
  "<p>The Secretariat has four core functions:</p>" + L(["<strong>Delivery planning support</strong>", "<strong>Performance monitoring</strong>", "<strong>Facilitation and problem-solving</strong>", "<strong>Coordination and communication</strong>"])),
 ("sec", "What is the scope of the BETP&rsquo;s facilitation?",
  "<p>The BETP drives delivery by facilitating access to the regulatory, financial and operational enablers that private sector projects need, across four stages. Note that the BETP does not directly finance investment projects.</p>" + diagram_html()),
 ("fin", "Does inclusion in the BETP mean a project is approved by Government or will be funded?",
  "<p><strong>No.</strong> Inclusion reflects readiness and strategic relevance. It does not commit Government to funding, and it does not bypass any statutory approval, licence or permit.</p>"),
 ("fin", "Does the BETP Secretariat fund projects?",
  "<p><strong>No.</strong> The Secretariat facilitates access to financing by linking projects to suitable investors and lenders.</p>"),
 ("fin", "How can financiers engage with the BETP?",
  "<p>Accreditation is for <strong>capital owners only</strong>: organisations that invest or lend from their own balance sheet, or from funds under a binding mandate, and that make the final investment decision themselves.</p>" + L(["Complete the <a href=\"financier-form.html\">Financier Information Form</a> on this website and provide evidence of funds.", "The BETP and the Botswana Investment and Trade Centre (BITC) conduct a joint KYC screening and due diligence.", "On accreditation you are notified and may request a briefing session."])),
 ("fin", "Can intermediaries engage with the BETP?",
  "<p>Yes, directly with project owners. Any arrangement between an intermediary and a project owner, including fees, is a matter between those parties. The Secretariat is not party to it and does not process Financier Information Forms from intermediaries.</p><p>Where an intermediary represents a capital owner, the capital owner completes the form in its own name and must complete the joint BETP and BITC KYC before being included in a project.</p>"),
 ("sec", "Can the Secretariat fast-track projects or bypass processes?",
  "<p>The Secretariat can remove bottlenecks within existing frameworks, but it cannot bypass established processes. Decisions remain with the relevant authority. Fast-tracking also depends on project owners providing information on time.</p>"),
 ("sec", "Who is my point of contact at the Secretariat?",
  "<p>Each BETP sector has a team in the Secretariat. Once engaged, a named team member is the project owner&rsquo;s main contact.</p><p>For general enquiries, email <a href=\"mailto:betpsecretariat@gov.bw\">betpsecretariat@gov.bw</a>.</p>"),
 ("own", "What is expected of project owners?",
  "<p>Project owners remain responsible for delivery. They are expected to:</p>" + L(["Develop and agree an implementation plan with milestones.", "Provide regular, accurate progress updates: weekly reporting on the BETP dashboard, and whenever requested.", "Ensure every financier, from angel to institutional, completes the joint BETP and BITC KYC before inclusion. For G2G financing, consult the Secretariat.", "Attend progress reviews and problem-solving sessions.", "Follow through on assigned actions on time."])),
 ("own", "Can the status of a project in the BETP portfolio be reviewed?",
  "<p>Yes. The portfolio is reviewed periodically. Where a project is no longer progressing, not engaging, or no longer meets the criteria, its status may be reviewed in consultation with the project owner.</p>"),
]

def faq_page():
    pre = ""
    chips = '<button class="chip is-active" data-tag="all" type="button">All questions</button>' + "".join(
        f'<button class="chip" data-tag="{k}" type="button">{v}</button>' for k, v in TAGS.items())
    items = ""
    for i, (tag, q, a) in enumerate(FAQS, 1):
        items += f'''<details class="qa" data-tag="{tag}" id="q{i}"><summary><span class="qa__n">{i:02d}</span><span class="qa__q">{q}</span><span class="qa__tag">{TAGS[tag]}</span></summary><div class="qa__a">{a}</div></details>\n'''
    return (head("Frequently Asked Questions", "Answers about the Botswana Economic Transformation Programme: how it works, how financiers engage and what project owners need to do.", pre) + header(pre, "faq") + f'''
  <main id="top">
    <section class="phero phero--economic phero--plain">
      <div class="phero__shade"></div>
      <div class="container phero__inner">
        <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span>/</span><span aria-current="page">FAQs</span></nav>
        <h1>Frequently asked questions</h1>
        <p class="lead">How the BETP works, how financiers and intermediaries engage, and what is expected of project owners.</p>
      </div>
    </section>
    <section class="section">
      <div class="container faq">
        <div class="faq__tools">
          <div class="chips" id="faqTags" role="group" aria-label="Filter questions by topic">{chips}</div>
          <button class="btn btn--ghost-dark btn--sm" id="faqToggle" type="button">Expand all</button>
        </div>
        <div class="faq__list" id="faqList">
{items}        </div>
        <p class="faq__empty" id="faqEmpty" hidden>No questions in this topic.</p>
        <div class="faq__more panel" id="ask">
          <h3>Can&rsquo;t find your answer? Ask us.</h3>
          <p>Send your question to the BETP Secretariat. Questions we get often are added to this page.</p>
          <form class="askform" id="askForm" novalidate>
            <div class="askform__row">
              <label>Your name<input type="text" name="name" autocomplete="name" required /></label>
              <label>Your email<input type="email" name="email" autocomplete="email" required /></label>
            </div>
            <label>I am a
              <select name="who"><option>Project owner</option><option>Financier / capital owner</option><option>Intermediary / adviser</option><option>Business or SMME</option><option>Member of the public</option><option>Media</option></select>
            </label>
            <label>Your question<textarea name="question" rows="4" required></textarea></label>
            <button class="btn btn--navy" type="submit">Send your question</button>
            <p class="askform__status" id="askStatus" role="status"></p>
          </form>
          <p class="askform__alt">Or call <a href="tel:{PHONE_TEL}">{PHONE_TXT}</a>.</p>
        </div>
      </div>
    </section>
''' + cta("BETP enquiry", pre) + "  </main>\n" + footer(pre))

# ------------------------------------------------------- Mid-Year Review
REVIEW_TEXT = [
 "The BETP Secretariat has finalised the Botswana Economic Transformation Programme Mid-Year Review 2026, reporting on progress achieved across the nine priority sectors over the first six months of implementation.",
 "The Review is structured around three main areas. First, <strong>structural enhancements</strong>, covers reforms directed at the conditions shared across the project pipeline, including land access, financial sector regulation and digital infrastructure, addressing the constraints that would otherwise slow a broad range of projects rather than any single one. The second, <strong>key project progress</strong>, sets out the specific support brokered for individual priority projects, including financing, offtake agreements, land facilitation and cross-border market access, reflecting BETP&rsquo;s direct role as an intermediary between government and the private sector. The third, <strong>legislative reforms</strong>, reports on the legal and regulatory changes advanced in coordination with the relevant ministries and regulators to build the foundations on which whole groups of projects depend.",
 "Together, these three areas represent not separate workstreams but layers of a single coordinated effort to move the Programme from strategy into delivery.",
]
PDF = "documents/BETP-Mid-Year-Review-2026.pdf"

def review_page():
    pre = ""
    body = "".join(f"<p>{t}</p>" for t in REVIEW_TEXT)
    return (head("Mid-Year Review 2026", "Read or download the BETP Mid-Year Review 2026: progress across the nine priority sectors in the first six months of implementation.", pre) + header(pre, "review") + f'''
  <main id="top">
    <section class="review">
      <div class="container review__grid">
        <div class="review__viewer">
          <object data="{PDF}#view=FitH" type="application/pdf" aria-label="BETP Mid-Year Review 2026, PDF viewer">
            <a href="{PDF}" target="_blank" rel="noopener" class="review__fallback"><img src="images/mid-year-review-cover.jpg" alt="Cover of the BETP Mid-Year Review 2026" /><span>Your browser cannot show the PDF here. Click to open it.</span></a>
          </object>
        </div>
        <div class="review__text">
          <p class="eyebrow">Mid-Year Review 2026</p>
          <h1>BETP Mid-Year Review 2026</h1>
          {body}
          <p class="review__cta">Click below to download the BETP Mid Year Review 2026.</p>
          <div class="review__btns">
            <a class="btn btn--pill" href="{PDF}" download="BETP-Mid-Year-Review-2026.pdf">Download <span aria-hidden="true">&darr;</span></a>
            <a class="btn btn--ghost" href="{PDF}" target="_blank" rel="noopener">Open in a new tab</a>
          </div>
          <p class="review__meta">PDF &middot; 86 pages &middot; 3.1 MB</p>
        </div>
      </div>
    </section>
  </main>
''' + footer(pre))

# ----------------------------------------------------------- Financier form
def req(label, inner, hint=""):
    h = f'<small>{hint}</small>' if hint else ""
    return f'<div class="ff__row"><div class="ff__label"><span class="ff__dot" aria-hidden="true"></span>{label}{h}</div><div class="ff__ctl">{inner}</div></div>'

def form_page():
    pre = ""
    countries = ["Botswana","South Africa","Namibia","Zimbabwe","Zambia","Mozambique","Angola","Tanzania","Kenya","Nigeria","Ghana","Egypt","Mauritius","United Kingdom","United States","Germany","France","Netherlands","China","India","United Arab Emirates","Saudi Arabia","Japan","Other"]
    copt = "".join(f'<option{" selected" if c=="Botswana" else ""}>{c}</option>' for c in countries)
    sectors = ["Agriculture","Manufacturing","Financial Services and Digitalisation","Infrastructure","Tourism","Energy","Mining","Education","Healthcare","Social Protection"]
    sopt = "".join(f'<label class="ms__opt"><input type="checkbox" value="{s}" /> {s}</label>' for s in sectors)
    def upload(name, label, multi=False):
        m = " multiple" if multi else ""
        return f'''<div class="drop" data-name="{name}"><input type="file" name="{name}" id="f_{name}"{m} accept=".pdf,.png,.jpg,.jpeg,.doc,.docx" /><label for="f_{name}"><strong>Choose a file</strong> or drag it here<small>PDF, image or Word. Up to 10 MB each.</small></label><ul class="drop__list"></ul></div>'''
    return (head("Financier Information Form", "Capital owners can register their interest in financing BETP projects. Complete the Financier Information Form.", pre) + header(pre, "form") + f'''
  <main id="top">
    <section class="phero phero--economic phero--plain">
      <div class="phero__shade"></div>
      <div class="container phero__inner">
        <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span>/</span><span aria-current="page">Financier Information Form</span></nav>
        <h1>Financier Information Form</h1>
        <p class="lead">For capital owners who want to finance or invest in BETP projects.</p>
      </div>
    </section>
    <section class="section section--tint ff-section">
      <div class="container ff-wrap">
        <div class="ff__notice">
          <h2>Before you begin</h2>
          <p>Thank you for your interest in the Botswana Economic Transformation Programme. This form is for <strong>capital owners only</strong>: organisations that invest or lend from their own balance sheet, or from funds they manage under a binding mandate, and that make the final investment decision themselves. This includes commercial banks, development finance institutions, pension and sovereign funds, insurers, licensed asset managers, fund managers with committed capital, and corporates or family offices investing their own funds.</p>
          <p><strong>Applications from intermediaries are not processed.</strong> Brokers, arrangers, advisers, placement agents and introducers are welcome to engage project owners directly. Any arrangement between an intermediary and a project owner, including fees, is a matter between those parties, and the BETP Secretariat is not involved. Where an intermediary represents a capital owner, the capital owner should complete this form in its own name.</p>
          <p>Applicants will be asked to provide evidence of funds, such as audited financial statements, a regulatory license with assets under management, or proof of committed capital. See also the <a href="faq.html#q8">FAQs</a>.</p>
        </div>

        <form class="ff" id="ff" novalidate>
          <ol class="ff__steps" aria-label="Form progress">
            <li class="is-active"><span>1</span>Organisation</li><li><span>2</span>Contact</li><li><span>3</span>Financing</li><li><span>4</span>Track record</li>
          </ol>
          <div class="ff__alert" id="ffAlert" role="alert" hidden></div>

          <fieldset class="ff__page is-active" data-step="1"><legend>Organisation Details</legend>
            {req("Legal Name of the Organisation", '<input type="text" name="legal_name" required autocomplete="organization" />')}
            {req("Country of Registration", f'<select name="country" required>{copt}</select>')}
            {req("Registration / Incorporation Number", '<input type="text" name="reg_number" required />')}
            {req("Date Established", '<input type="date" name="established" id="established" required />')}
            {req("Registered Address", '<textarea name="address" rows="3" required></textarea>')}
            {req("Website", '<input type="url" name="website" placeholder="https://" required />')}
            <div class="ff__nav"><span></span><button type="button" class="btn btn--navy" data-next>Next Page &rarr;</button></div>
          </fieldset>

          <fieldset class="ff__page" data-step="2"><legend>Primary Contact Person</legend>
            {req("Full Name", '<input type="text" name="contact_name" required autocomplete="name" />')}
            {req("Position / Title", '<input type="text" name="contact_title" required autocomplete="organization-title" />')}
            {req("Email Address", '<input type="email" name="contact_email" required autocomplete="email" />')}
            {req("Passport Copy", upload("passport", "Passport"))}
            <div class="ff__nav"><button type="button" class="btn btn--ghost-dark" data-back>&larr; Back</button><button type="button" class="btn btn--navy" data-next>Next Page &rarr;</button></div>
          </fieldset>

          <fieldset class="ff__page" data-step="3"><legend>Financing Preferences</legend>
            {req("Type of Financing Offered", '<div class="checks" data-group="financing_type"><label><input type="checkbox" name="financing_type" value="Equity" /> Equity</label><label><input type="checkbox" name="financing_type" value="Debt" /> Debt</label><label><input type="checkbox" name="financing_type" value="Grants" /> Grants</label></div>')}
            {req("Indicate an average retainer fee expected from project owners (%)", '<input type="number" name="retainer_pct" min="0" max="100" step="0.1" inputmode="decimal" required />')}
            {req("Indicate an average success fee expected from project owners (%)", '<input type="number" name="success_pct" min="0" max="100" step="0.1" inputmode="decimal" required />')}
            {req("Minimum Deal Size (USD)", '<input type="number" name="min_deal" id="minDeal" min="0" step="any" inputmode="decimal" required />')}
            {req("Maximum Deal Size (USD)", '<input type="number" name="max_deal" id="maxDeal" min="0" step="any" inputmode="decimal" required />')}
            {req("Indicate Sectors of Interest", f'<div class="ms" id="ms"><button type="button" class="ms__btn" aria-expanded="false"><span class="ms__tags"><em>Select sectors</em></span><span class="ms__caret" aria-hidden="true"></span></button><div class="ms__panel" hidden>{sopt}</div></div>')}
            {req("Is the provision of a government guarantee a prerequisite for the funding?", '<div class="opts" data-group="guarantee"><label><input type="radio" name="guarantee" value="Yes" required /><b>A</b> Yes</label><label><input type="radio" name="guarantee" value="No" /><b>B</b> No</label></div>')}
            {req("Are you the principal investor / lender or acting as an intermediary / broker?", '<div class="opts" data-group="role"><label><input type="radio" name="role" value="Principal Investor" required /><b>A</b> Principal Investor</label><label><input type="radio" name="role" value="Intermediary/Broker" /><b>B</b> Intermediary/Broker</label></div><div class="ff__inline-note" id="interNote" hidden><strong>Please note:</strong> applications from intermediaries are not processed. If you represent a capital owner, the capital owner should complete this form in its own name.</div>')}
            <div id="interWrap" hidden>{req("If acting as an intermediary, who is the ultimate source of capital?", '<textarea name="ultimate_source" id="ultimateSource" rows="3"></textarea>')}</div>
            <div class="ff__nav"><button type="button" class="btn btn--ghost-dark" data-back>&larr; Back</button><button type="button" class="btn btn--navy" data-next>Next Page &rarr;</button></div>
          </fieldset>

          <fieldset class="ff__page" data-step="4"><legend>Track Record</legend>
            {req("List up to 3 transactions closed in the past 3 years, including transaction size, year and your role", '<textarea name="transactions" rows="5" required></textarea>')}
            {req("Please indicate any current projects or investments in Botswana or within the region", '<textarea name="current_projects" rows="4" required></textarea>')}
            {req("If you are the intermediary / broker, kindly provide any additional information about your organisation&rsquo;s investment strategy", '<textarea name="strategy" rows="4"></textarea>')}
            {req("If you are the principal investor, kindly upload the latest audited Financial Statements. If you are the intermediary / broker, kindly upload documents supporting past transactions (e.g. Memorandum of Understanding, engagement letters, contact references)", upload("supporting_docs", "Supporting documents", True))}
            <label class="ff__confirm"><input type="checkbox" id="confirm" name="confirm" required /> I confirm the information provided is accurate and that I am authorised to submit it on behalf of the organisation.</label>
            <div class="ff__nav"><button type="button" class="btn btn--ghost-dark" data-back>&larr; Back</button><button type="submit" class="btn btn--navy">Submit Form &rarr;</button></div>
          </fieldset>
        </form>

        <div class="ff__done" id="ffDone" hidden tabindex="-1"></div>
      </div>
    </section>
  </main>
  <script src="js/financier-form.js"></script>
''' + footer(pre))



# ------------------------------------------------------------ Learn more
# ------------------------------------------------------------ search index
def _txt(h):
    import re as _re
    return _re.sub(r"\s+", " ", _re.sub(r"<[^>]+>", " ", html.unescape(h))).strip()

def search_index():
    items = []
    def add(t, title, url, text, kind):
        items.append({"k": kind, "t": title, "u": url, "x": _txt(text)[:6000]})
    for t, title, url, text in [
        ("Home", "Home", "index.html", "Botswana Economic Transformation Programme official programme of the Government of Botswana"),
        ("Home", "Our True North", "about.html", "True North compass vision high income digitally enabled export-driven diversified foreword President Vice President Boko Gaolathe A complete redesign of Botswana's economic architecture. Launched July 2025 NDP 12 Secretariat four transformation objectives job creation diversification digitalisation high-income"),
        ("Home", "Our journey: four phases", "about.html#journey", "Diagnostics strategic alignment BETP Labs execution Big Fast Results"),
        ("Home", "BETP Year One", "year-one.html", "One year of building together infographic slides gallery banking land farming health skills"),
        ("Home", "Priority sectors", "sectors/index.html", "Tourism agriculture manufacturing financial services energy mining infrastructure healthcare education social protection"),
        ("Home", "Investment projects", "projects/index.html", "186 projects one national pipeline battery metals refinery IV fluids clean mobility agro-processing"),
        ("Home", "News", "index.html#news", "BETP news and updates"),
        ("Home", "Engage with the BETP", "engage.html", "The BETP Conversations PUO outreach partner with the BETP SMMEs cooperatives"),
        ("Home", "Contact us", "index.html#contact", f"Address Ministry of Finance Government Enclave Gaborone Botswana telephone {PHONE_TXT} email betpsecretariat@gov.bw Facebook"),
        ("Resources", "Mid-Year Review 2026", "mid-year-review.html", " ".join(REVIEW_TEXT) + " download PDF"),
        ("Resources", "FAQs", "faq.html", "Frequently asked questions"),
        ("Resources", "Financier Information Form", "financier-form.html", "Capital owners only evidence of funds KYC BITC accreditation equity debt grants deal size passport audited financial statements"),
        ("Resources", "All projects", "projects/index.html", "Browse all BETP projects by sector"),
    ]: add(t, title, url, text, t)
    for x in SECTORS:
        add("Sector", x["name"], f'sectors/{x["slug"]}.html', x["lead"] + " " + " ".join(x["about"]) + " " + " ".join(x.get("overview", [])), "Sector")
    for q in PROJECTS:
        add("Project", q["name"], f'projects/{q["slug"]}.html', f'{SLUG[q["sector"]]["name"]} {q["loc"]} {q["stage"]} {q["summary"]} ' + " ".join(q["body"]), "Project")
        items[-1].update({"s": SLUG[q["sector"]]["name"], "su": f'sectors/{q["sector"]}.html', "l": q["loc"], "g": q["stage"], "sm": _txt(q["summary"])})
    for i, (tag, qn, a) in enumerate(FAQS, 1):
        add("FAQ", _txt(qn), f"faq.html#q{i}", a, "FAQ")
    return items


# ------------------------------------------------- pages built from home partials
PART = ROOT / "tools" / "partials"
def part(name): return (PART / f"{name}.html").read_text(encoding="utf-8")

def simple_hero(title, lead, crumb, photo=None, pos="center", pre=""):
    st = f' style="{hero_style(photo, pos, pre)}"' if photo else ""
    plain = "" if photo else " phero--plain"
    return f"""    <section class="phero phero--economic{plain}"{st}>
      <div class="phero__shade"></div>
      <div class="container phero__inner">
        <nav class="crumbs" aria-label="Breadcrumb"><a href="{pre}index.html">Home</a><span>/</span><span aria-current="page">{crumb}</span></nav>
        <h1>{title}</h1>
        <p class="lead">{lead}</p>
      </div>
    </section>
"""

def partial_page(file, title, desc, current, hero, body, extra_js=""):
    extra = "".join(f'  <script src="js/{j}.js"></script>\n' for j in extra_js.split() if j)
    return (head(title, desc, "") + header("", current) + '  <main id="top">\n' + hero + body + "  </main>\n" + footer("", js="main", extra=extra))

FOREWORDS = [
  dict(role="President of the Republic of Botswana", name="Adv. Duma Gideon Boko", short="President", img="president.jpg", pos="center 10%",
    title="Foreword by the President",
    paras=["Fellow citizens and partners,",
      "It is with pride and conviction that I present the Botswana Economic Transformation Programme (BETP) Opportunities Compendium, a document not of aspiration alone, but of ambition in motion. It is a reflection of our shared progress, our collective determination, and our steadfast belief that Botswana\u2019s best days lie ahead.",
      "When I stood before Parliament to deliver the 2025 State of the Nation Address, I reaffirmed a simple but profound truth: that transformation is not an event, it is a discipline. It requires courage to reform, vision to build, and partnership to sustain. This report embodies that discipline. It is our invitation to investors, innovators, and global allies to join us in shaping a new era of growth for Botswana; one anchored in transparency, innovation, and shared prosperity.",
      "Our economic renewal is guided by three convictions. First, that a growth mindset is our greatest national resource; calling every citizen and investor to see possibility where others see constraint. Second, that inclusive industrialisation is not a slogan, but a strategy; one that creates jobs, deepens local value chains, and turns each district into an engine of productivity. Third, that governance and equity remain our moral foundation; ensuring that opportunity is not the privilege of a few, but the right of all.",
      "Let us chart this journey together. Transforming Botswana into a diversified, inclusive, and sustainable economy that delivers dignity and prosperity for every citizen.",
      "Pula."]),
  dict(role="Vice President and Minister of Finance, Republic of Botswana", name="Ndaba Nkosinathi Gaolathe", short="Vice President", img="vice-president.jpg", pos="center 12%",
    title="Foreword by the Vice President",
    paras=["Botswana stands at a pivotal point in its development. For decades, we have built a record of stability, good governance, and prudent resource management. Yet, as global and domestic challenges evolve, business as usual will not suffice. We must transform our economy, our approach to delivery, and how we measure success.",
      "The Botswana Economic Transformation Programme (BETP) is our collective response. Anchored in evidence, collaboration, and disciplined execution, it reimagines government as an enabler of private sector growth, innovation, and opportunity for all Batswana.",
      "This report captures our journey: from early diagnostics, to the Call for Ideas with 6,925 submissions, and the Labs where 186 projects were refined into actionable plans. BETP is about translating plans into projects, and projects into measurable outcomes that improve lives.",
      "Achieving our True North: A high-income, digitally enabled, export-driven, and people-centric Botswana requires urgency, unity, and accountability from all sectors of society. Let this document be a record of progress and a reminder that Botswana\u2019s transformation is a choice we must make together.",
      "We therefore invite partners and investors to join us in co-financing these high-impact projects, unlocking shared value and accelerating Botswana\u2019s transformation."]),
]

COMPASS = '''<svg class="compass" viewBox="0 0 200 200" aria-hidden="true" focusable="false"><circle cx="100" cy="100" r="92" fill="none" stroke="currentColor" stroke-opacity=".35" stroke-width="1.5"/><circle cx="100" cy="100" r="76" fill="none" stroke="currentColor" stroke-opacity=".2" stroke-width="1"/><g stroke="currentColor" stroke-opacity=".5" stroke-width="2">''' + "".join(f'<line x1="100" y1="8" x2="100" y2="{8 + (14 if i % 3 == 0 else 8)}" transform="rotate({i*15} 100 100)"/>' for i in range(24)) + '''</g><polygon points="100,22 112,100 100,92 88,100" fill="#E0A526"/><polygon points="100,178 88,100 100,108 112,100" fill="currentColor" fill-opacity=".45"/><circle cx="100" cy="100" r="5" fill="#0B2545" stroke="#E0A526" stroke-width="2"/><text x="100" y="17" text-anchor="middle" font-size="11" font-weight="700" fill="#E0A526" font-family="Plus Jakarta Sans,Inter,sans-serif" transform="translate(0,-2)"></text></svg>'''

def foreword_html(f, flip):
    body = "".join(f"<p>{E(t)}</p>" for t in f["paras"])
    cls = " fw--flip" if flip else ""
    return f'''<article class="fw{cls}">
          <figure class="fw__photo"><img src="images/{f["img"]}" alt="{E(f["name"])}, {E(f["role"])}" loading="lazy" style="object-position:{f["pos"]}" /><figcaption><strong>{E(f["name"])}</strong><span>{E(f["role"])}</span></figcaption></figure>
          <div class="fw__text"><p class="eyebrow eyebrow--dark">{E(f["short"])}</p><h3>{E(f["title"])}</h3>{body}<p class="fw__sign"><strong>{E(f["name"])}</strong><br>{E(f["role"])}</p></div>
        </article>'''

def about_page():
    tiles = "".join(
        f'<a class="lm-sector" href="sectors/{x["slug"]}.html"><span class="lm-sector__img" style="{("background-image:url(images/" + x["photo"] + ")") if x["photo"] else ""}"></span><span class="lm-sector__body"><small>{x["group"]}</small><strong>{E(x["name"])}</strong></span></a>'
        for x in SECTORS)
    minis = "".join(f'<a class="yo-mini" href="year-one.html"><img src="images/year-one/slide-{n:02d}.jpg" alt="Year One: {E(YO_TITLES[n])}" loading="lazy" /><span>{E(YO_TITLES[n])}</span></a>' for n in (2,3,6,7))
    cover = f"""    <section class="tn-cover">
      <div class="tn-cover__bg"></div>
      <div class="container tn-cover__inner">
        <div class="tn-cover__text">
          <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a><span>/</span><span aria-current="page">Our True North</span></nav>
          <p class="eyebrow">True North</p>
          <h1>Every great journey needs a compass.</h1>
          <p class="lead">The True North provides that compass for Botswana: a shared vision that ensures all development pathways lead to one collective destination.</p>
          <div class="tn-cover__cta"><a class="btn btn--gold" href="#forewords">Read the forewords</a><a class="btn btn--ghost" href="#journey">Our journey</a></div>
        </div>
        <div class="tn-cover__art">{COMPASS}<span class="tn-cover__n">N</span></div>
      </div>
    </section>
    <section class="tn-vision">
      <div class="container">
        <p class="eyebrow">Our destination</p>
        <blockquote>A high income Botswana that is digitally enabled, export driven and economically diversified, where every citizen is employed, empowered and fulfilled.</blockquote>
        <ul class="tn-pillars">
          <li><span>01</span><strong>High income</strong></li>
          <li><span>02</span><strong>Digitally enabled</strong></li>
          <li><span>03</span><strong>Export driven</strong></li>
          <li><span>04</span><strong>Economically diversified</strong></li>
        </ul>
        <p class="tn-people">And for every citizen: <b>employed</b>, <b>empowered</b> and <b>fulfilled</b>.</p>
      </div>
    </section>
    <section class="section section--tint" id="forewords">
      <div class="container">
        <div class="section__head"><p class="eyebrow eyebrow--dark">Forewords</p><h2>A word from the nation\u2019s leadership.</h2><p>The President and the Vice President set out why Botswana is transforming and invite partners to join.</p></div>
        <div class="fw-list">{foreword_html(FOREWORDS[0], False)}{foreword_html(FOREWORDS[1], True)}</div>
      </div>
    </section>
"""
    more = f"""
    <section class="section section--tint">
      <div class="container">
        <div class="section__head"><p class="eyebrow eyebrow--dark">How the BETP helps</p><h2>Facilitating the enablers projects need.</h2><p>The BETP does not directly finance investment projects. It helps projects reach the regulatory, financial and operational enablers they need to deliver.</p></div>
        {diagram_html()}
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="section__head"><p class="eyebrow eyebrow--dark">Priority sectors</p><h2>Ten sectors, one programme.</h2><p>Select a sector to read about it and see its projects.</p></div>
        <div class="lm-sectors">{tiles}</div>
      </div>
    </section>
    <section class="section section--night">
      <div class="container">
        <div class="section__head section__head--row">
          <div><p class="eyebrow">BETP Year One</p><h2>What changed in year one.</h2></div>
          <a class="btn btn--gold" href="year-one.html">Watch the slideshow</a>
        </div>
        <div class="yo-minis">{minis}</div>
      </div>
    </section>
    <section class="section section--tint">
      <div class="container">
        <div class="section__head"><p class="eyebrow eyebrow--dark">Keep exploring</p><h2>More ways to learn and take part.</h2></div>
        <div class="lm-links">
          <a href="mid-year-review.html"><strong>Mid-Year Review 2026</strong><span>Read or download the six-month progress report.</span></a>
          <a href="faq.html"><strong>FAQs</strong><span>How the BETP works and what is expected of project owners.</span></a>
          <a href="financier-form.html"><strong>Financier Information Form</strong><span>For capital owners who want to finance BETP projects.</span></a>
          <a href="projects/index.html"><strong>All projects</strong><span>Browse the project pipeline by sector.</span></a>
        </div>
      </div>
    </section>
"""
    return partial_page("about.html", "Our True North", "Our True North: the BETP vision of a high-income, digitally enabled, export-driven and diversified Botswana, the forewords by the President and Vice President, and how the programme works.", "about",
        cover,
        part("about") + part("stats") + part("journey") + more + cta("BETP enquiry", ""))

def yearone_page():
    return partial_page("year-one.html", "BETP Year One", "One year of building together: the BETP Year One infographic slideshow.", "yo",
        simple_hero("BETP Year One", "A year of progress, slide by slide.", "Year One"),
        part("yearone") + part("lightbox"), "year-one")

def engage_page():
    return partial_page("engage.html", "Engage with the BETP", "The BETP Conversations, PUO community outreach and ways to partner with the BETP.", "engage",
        simple_hero("Engage with the BETP", "Conversations, community outreach and partnerships.", "Engage", "photos/panel-discussion.jpg", "center 40%"),
        part("engage"))

def sectors_index_page():
    pre = "../"
    body = part("sectors")
    # the partial is written for the root; re-root its relative paths for sectors/index.html
    body = re.sub(r'(src|href)="(images/)', r'\1="../\2', body)
    body = re.sub(r'href="sectors/', 'href="', body)
    body = body.replace('View projects', 'View sector')
    return (head("Sectors", "The BETP priority sectors: select a sector to read about it and see its projects.", pre) + header(pre, "sectors") + '  <main id="top">\n'
        + simple_hero("Priority sectors", "Ten sectors, each with its own True North.", "Sectors", "photos/groundbreaking.jpg", "center 40%", pre)
        + body + cta("BETP sector enquiry", pre) + "  </main>\n" + footer(pre, js="main"))

def home_page():
    tiles = "".join(
        f'<a class="lm-sector" href="sectors/{x["slug"]}.html"><span class="lm-sector__img" style="{("background-image:url(images/" + x["photo"] + ")") if x["photo"] else ""}"></span><span class="lm-sector__body"><small>{x["group"]}</small><strong>{E(x["name"])}</strong></span></a>'
        for x in SECTORS)
    minis = "".join(f'<a class="yo-mini" href="year-one.html"><img src="images/year-one/slide-{n:02d}.jpg" alt="Year One: {E(YO_TITLES[n])}" loading="lazy" /><span>{E(YO_TITLES[n])}</span></a>' for n in (2,3,6,7))
    teaser = f"""
    <section class="section">
      <div class="container">
        <div class="section__head section__head--row">
          <div><p class="eyebrow eyebrow--dark">Priority sectors</p><h2>Ten sectors, one programme.</h2></div>
          <a class="btn btn--navy" href="sectors/index.html">View all sectors</a>
        </div>
        <div class="lm-sectors">{tiles}</div>
      </div>
    </section>
    <section class="section section--night">
      <div class="container">
        <div class="section__head section__head--row">
          <div><p class="eyebrow">BETP Year One</p><h2>One year of building together.</h2></div>
          <a class="btn btn--gold" href="year-one.html">Watch the slideshow</a>
        </div>
        <div class="yo-minis">{minis}</div>
      </div>
    </section>
"""
    review = """    <section class="band-review" id="mid-year-review">
      <div class="container band-review__inner">
        <a href="mid-year-review.html" aria-label="Open the Mid-Year Review 2026"><img src="images/mid-year-review-cover.jpg" alt="Cover of the BETP Mid-Year Review 2026" loading="lazy" /></a>
        <div>
          <p class="eyebrow">New publication</p>
          <h2>BETP Mid-Year Review 2026</h2>
          <p>Progress across the nine priority sectors in the first six months of implementation: structural enhancements, key project progress and legislative reforms.</p>
          <div class="band-review__btns"><a class="btn btn--pill" href="mid-year-review.html">Read the review</a><a class="btn btn--ghost" href="documents/BETP-Mid-Year-Review-2026.pdf" download>Download PDF</a></div>
        </div>
      </div>
    </section>
"""
    news = part("news")
    news = news[:news.index('<section class="band-review"')] if False else news
    # the news partial starts with the review band; keep only the news section
    news = news[news.index('<section class="section" id="news">'):]
    body = part("hero") + part("quicklinks") + part("stats") + teaser + review + "    " + news
    return (head("BETP | Botswana Economic Transformation Programme", "The Botswana Economic Transformation Programme (BETP): 186 investment-ready projects, P514 billion in targeted investment and 512,000 jobs by 2036.", "", body="", full_title=True)
            + header("", "home") + '  <main id="top">\n' + body + "  </main>\n" + footer("", js="main"))

# ------------------------------------------------------------------- main
def write(rel, content):
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

for s in SECTORS:   write(f"sectors/{s['slug']}.html", sector_page(s))
for p in PROJECTS:  write(f"projects/{p['slug']}.html", project_page(p))
write("projects/index.html", projects_index())
write("index.html", home_page())
write("about.html", about_page())
write("year-one.html", yearone_page())
write("engage.html", engage_page())
write("sectors/index.html", sectors_index_page())
write("faq.html", faq_page())
import json as _json
(ROOT / "js" / "search-index.js").write_text("window.BETP_INDEX = " + _json.dumps(search_index(), ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
write("mid-year-review.html", review_page())
write("financier-form.html", form_page())
print(f"Built {len(SECTORS)} sector pages, {len(PROJECTS)} project pages and the projects directory.")
