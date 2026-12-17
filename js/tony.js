// Tony: a friendly guide that answers from this website's own content (js/search-index.js).
// He is a rule-based helper, not a generative AI, so he only repeats what the site says.
// He understands plain questions such as "what sector is TEMCO Hospital in?" by matching
// project, sector and place names, and by reading the kind of question being asked.
(function () {
  var DATA = window.BETP_INDEX || [];
  var BASE = (function () {
    var s = document.currentScript && document.currentScript.src;
    return s ? s.replace(/js\/tony\.js(\?.*)?$/, "") : "";
  })();
  var STOP = "a an and are as at be by can do does for from has have how i in is it its me my of on or our so that the their there this to us was we what when where which who why will with you your about tell please".split(" ");
  var FB = "https://www.facebook.com/share/1EkquEVNN4/?mibextid=wwXIfr";
  var MAIL = '<a href="mailto:betpsecretariat@gov.bw">betpsecretariat@gov.bw</a>';
  var CHIPS = ["What is the BETP?", "What sector is TEMCO Hospital in?", "Which projects are in Tourism?", "How can financiers engage?", "Opening hours", "Follow the BETP on Facebook"];
  var last = null;                    // last page Tony answered from, so "more" works
  var ctx = { project: null, sector: null };   // what we were just talking about, so "where is it?" works
  var root, panel, log, input, launcher, opened = false;

  /* ---------------------------------------------------------------- helpers */
  function norm(s) { return s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); }
  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function link(u, t) { return '<a href="' + BASE + u + '">' + esc(t) + "</a>"; }
  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
  function trim(t, n) {
    if (t.length <= n) return t;
    var cut = t.slice(0, n), i = Math.max(cut.lastIndexOf(". "), cut.lastIndexOf("; "));
    return (i > n * 0.5 ? cut.slice(0, i + 1) : cut.replace(/\s+\S*$/, "") + "…");
  }
  function list(items) { return '<ul class="tony__list">' + items.map(function (i) { return "<li>" + i + "</li>"; }).join("") + "</ul>"; }
  function stem(w) { return w.length > 4 ? w.replace(/(ing|ed|es|s)$/, "") : w; }
  function dist1(a, b) {   // true when a and b are within one edit (typo tolerance)
    if (Math.abs(a.length - b.length) > 1) return false;
    var i = 0, j = 0, e = 0;
    while (i < a.length && j < b.length) {
      if (a[i] === b[j]) { i++; j++; continue; }
      if (++e > 1) return false;
      if (a.length > b.length) i++; else if (a.length < b.length) j++; else { i++; j++; }
    }
    return e + (a.length - i) + (b.length - j) <= 1;
  }
  function hour() { return new Date().getHours(); }
  function daypart() { var h = hour(); return h < 12 ? "Good morning" : h < 18 ? "Good afternoon" : "Good evening"; }

  /* Everyday spellings and text-speak are tidied before Tony reads a question. */
  var SLANG = [[/\bwhats\b|\bwats\b/g, "what is"], [/\bwat\b/g, "what"], [/\bwhos\b/g, "who is"], [/\bhows\b/g, "how is"], [/\bwheres\b/g, "where is"],
    [/\bu\b/g, "you"], [/\bur\b/g, "your"], [/\br\b/g, "are"], [/\b(pls|plz|plss)\b/g, "please"], [/\babt\b/g, "about"], [/\bhw\b/g, "how"], [/\bwher\b/g, "where"],
    [/\bppl\b/g, "people"], [/\bgovt\b/g, "government"], [/\bproj\b|\bprojs\b/g, "projects"], [/\bwanna\b/g, "want to"], [/\bgotta\b/g, "have to"]];
  function clean(q) {
    var n = norm(q).replace(/[’']/g, "").replace(/[?!.,;:()]+/g, " ");
    SLANG.forEach(function (s) { n = n.replace(s[0], s[1]); });
    return n.replace(/\s+/g, " ").trim();
  }

  /* ----------------------------------------------- vocabulary and typo repair */
  var SYN = {
    farm: "agriculture", farming: "agriculture", farmer: "agriculture", farmers: "agriculture", crops: "agriculture", crop: "agriculture", cattle: "agriculture", beef: "agriculture", livestock: "agriculture", food: "agriculture", dairy: "agriculture", chilli: "agriculture", hemp: "agriculture", moringa: "agriculture", agro: "agriculture",
    hospital: "healthcare", clinic: "healthcare", health: "healthcare", medical: "healthcare", medicine: "healthcare", doctors: "healthcare", nuclear: "healthcare", pharmaceutical: "healthcare",
    school: "education", university: "education", college: "education", skills: "education", students: "education", training: "education", literacy: "education", learning: "education",
    tourist: "tourism", tourists: "tourism", safari: "tourism", hotel: "tourism", lodge: "tourism", visitors: "tourism", resort: "tourism", wildlife: "tourism",
    diamond: "mining", diamonds: "mining", copper: "mining", coal: "mining", minerals: "mining", mine: "mining", mines: "mining", metals: "mining",
    electricity: "energy", power: "energy", solar: "energy", renewable: "energy", grid: "energy", carbon: "energy", pyrolysis: "energy",
    bank: "financial", banks: "financial", banking: "financial", payments: "financial", kyc: "financial", omang: "financial", digital: "financial", fintech: "financial", mobile: "financial", money: "financial", loan: "financing", loans: "financing", investor: "financier", investors: "financier", lender: "financier",
    road: "infrastructure", roads: "infrastructure", rail: "infrastructure", railway: "infrastructure", airport: "infrastructure", water: "infrastructure", wastewater: "infrastructure", broadband: "infrastructure", transport: "infrastructure",
    pension: "social", welfare: "social", poverty: "social", beneficiary: "social", beneficiaries: "social", empowerment: "social", factory: "manufacturing", factories: "manufacturing", industry: "manufacturing", assembly: "manufacturing", refinery: "manufacturing", job: "jobs", work: "jobs"
  };
  var VOCAB = null;
  function vocab() {
    if (VOCAB) return VOCAB;
    var seen = {}; VOCAB = [];
    DATA.forEach(function (d) { norm(d.t + " " + d.x).split(/[^a-z0-9]+/).forEach(function (w) { if (w.length > 3 && !seen[w]) { seen[w] = 1; VOCAB.push(w); } }); });
    VOCAB.has = seen;
    return VOCAB;
  }
  function fix(tok) {
    var v = vocab();
    if (tok.length < 5 || v.has[tok]) return tok;
    for (var i = 0; i < v.length; i++) if (dist1(tok, v[i])) return v[i];
    return tok;
  }
  function tokens(n) { return n.split(/[^a-z0-9]+/).filter(function (t) { return t.length > 1; }); }

  /* ------------------------------------------- knowing projects, sectors, places */
  var SECTORS = null, PROJ = null, LOCS = null;
  function sectors() { return SECTORS || (SECTORS = DATA.filter(function (d) { return d.k === "Sector"; })); }
  function sectorByKey(k) {
    if (!k || k.length < 4) return null;
    var s = sectors();
    for (var i = 0; i < s.length; i++) if (norm(s[i].t).split(/[^a-z]+/).some(function (w) { return w.indexOf(k) === 0; })) return s[i];
    return null;
  }
  function sectorByName(name) { var s = sectors(); for (var i = 0; i < s.length; i++) if (s[i].t === name) return s[i]; return null; }
  function projects() { return PROJ || (PROJ = DATA.filter(function (d) { return d.k === "Project"; })); }

  /* Which sector is the person talking about? Returns { sector, via, direct } */
  function findSector(n) {
    var tk = tokens(n), res = null;
    for (var i = 0; i < tk.length; i++) {
      var t = fix(tk[i]);
      if (t === "social" && /social protection/.test(n)) t = "social";
      var direct = sectorByKey(t);
      if (direct && ["and", "services"].indexOf(t) >= 0) direct = null;
      if (direct) return { sector: direct, via: t, direct: true };
      var key = SYN[t];
      if (key && !res) { var s = sectorByKey(key); if (s) res = { sector: s, via: t, direct: false }; }
    }
    return res;
  }

  /* Which project is named? Weighs rarer words in a project's name more heavily. */
  var PDF = null;
  function pdf(w) {
    if (!PDF) {
      PDF = {};
      projects().forEach(function (p) { var seen = {}; tokens(norm(p.t)).forEach(function (t) { t = stem(t); if (!seen[t]) { seen[t] = 1; PDF[t] = (PDF[t] || 0) + 1; } }); });
    }
    return PDF[w] || 0;
  }
  function findProjects(n) {
    var PGEN = ["project", "projects", "betp", "programme", "any", "sector", "sectors", "tell", "show", "information", "details", "initiative", "initiatives", "list"];
    var qt = tokens(n).filter(function (t) { return STOP.indexOf(t) < 0 && PGEN.indexOf(t) < 0; }).map(stem);
    if (!qt.length) return [];
    var N = projects().length, out = [];
    projects().forEach(function (p) {
      var nt = tokens(norm(p.t)).filter(function (t) { return STOP.indexOf(t) < 0; }), got = 0, total = 0, rare = false, matched = 0, matchedQ = {};
      nt.forEach(function (t) {
        var s = stem(t), w = Math.log((N + 1) / (pdf(s) + 1)) + 1;
        total += w;
        var hit = qt.some(function (q) { return q === s || (q.length > 4 && s.length > 4 && dist1(q, s)); });
        if (hit) { got += w; matched++; if (pdf(s) <= 2) rare = true; qt.forEach(function (q) { if (q === s || (q.length > 4 && s.length > 4 && dist1(q, s))) matchedQ[q] = 1; }); }
      });
      if (n.indexOf(norm(p.t)) >= 0) { got = total; rare = true; }
      var sc = total ? got / total : 0;
      var allQ = qt.every(function (q) { return matchedQ[q]; });   // every distinctive word asked is in this name
      if (rare && allQ && matched >= 1) sc = Math.max(sc, 0.6);
      if (rare && (sc >= 0.55 || (matched >= 2 && sc >= 0.35))) out.push({ p: p, s: sc });
    });
    out.sort(function (a, b) { return b.s - a.s; });
    return out;
  }

  function findLoc(n) {
    var skip = "national botswana district districts region regions central north east west south international airport network rail confirmed hub".split(" ");
    var qt = tokens(n).map(stem), hits = [];
    projects().forEach(function (p) {
      if (!p.l) return;
      var words = tokens(norm(p.l)).filter(function (w) { return w.length > 3 && skip.indexOf(w) < 0; });
      if (words.some(function (w) { return qt.indexOf(stem(w)) >= 0; })) hits.push(p);
    });
    return hits;
  }

  function projectLine(p) {
    return link(p.u, p.t) + ' <span class="tony__tag">' + esc(p.g) + "</span>";
  }
  function sectorWord(s) { return '<a href="' + BASE + s.u + '">' + esc(s.t) + "</a>"; }
  function inSector(name) { return projects().filter(function (p) { return p.s === name; }); }

  /* --------------------------------------------- reading the kind of question */
  function understand(q) {
    var n = clean(q);
    if (!n) return null;
    var pm = findProjects(n), sx = findSector(n), lc = findLoc(n);
    var P = null, amb = null;
    if (pm.length) {
      if (pm[0].s >= 0.99 || pm.length === 1 || pm[0].s - pm[1].s > 0.12) P = pm[0].p;
      else amb = pm.slice(0, 4);
    }
    var pronoun = /\b(it|this one|that one|that project|this project)\b/.test(n);
    if (!P && !amb && pronoun && ctx.project) P = ctx.project;
    var hasSectorWord = /\b(sector|sectors|industry|category|categories)\b/.test(n);
    var asksWhere = /\b(where|located|location|situated|based|which (town|city|district|area))\b/.test(n);
    var asksStage = /\b(stage|status|progress|phase|how far|update|implementation|implemented|delivered|started|operating|pipeline)\b/.test(n);
    var asksSectorOf = /\b(what|which|whats)\b.*\b(sector|industry|category)\b/.test(n) || /\b(sector|industry|category)\b.*\b(is|are|does|do)\b.*\b(in|under|belong|fall|fit|part)\b/.test(n) || /\b(fall|falls|belong|belongs|fit|fits|classified|filed|grouped)\b.*\b(under|in|into|within)\b/.test(n) || /\bpart of (which|what)\b/.test(n);
    var asksList = /\b(projects?|initiatives?|list|show|examples?|happening|going on|doing)\b/.test(n);
    var asksCount = /\bhow many\b/.test(n);

    if (amb) return { r: "I found a few projects that match. Which one do you mean?" + list(amb.map(function (m) { return projectLine(m.p); })) };

    // "Which sector has the most projects?"
    if (/\b(most|biggest|largest|busiest|fewest|least)\b/.test(n) && /\b(projects?|initiatives?)\b/.test(n) && /\bsector/.test(n)) {
      var counts = sectors().map(function (s) { return { s: s, c: inSector(s.t).length }; }).sort(function (a, b) { return b.c - a.c; });
      var few = /fewest|least/.test(n), top = few ? counts[counts.length - 1] : counts[0];
      return { r: (few ? "Fewest: " : "Most: ") + sectorWord(top.s) + " with <strong>" + top.c + "</strong> project" + (top.c === 1 ? "" : "s") + " listed so far. For the full picture: " + counts.map(function (c) { return esc(c.s.t) + " " + c.c; }).join(", ") + ".", s: top.s };
    }

    if (P) {
      ctx.project = P; last = P;
      var sec = sectorByName(P.s);
      if (asksSectorOf || (hasSectorWord && !asksList)) return { r: "<strong>" + link(P.u, P.t) + "</strong> is in the " + (sec ? sectorWord(sec) : esc(P.s)) + " sector.", f: P };
      if (asksWhere) {
        var loc = P.l && P.l !== "To be confirmed" ? esc(P.l) : null;
        return { r: loc ? "<strong>" + link(P.u, P.t) + "</strong> is located in " + loc + "." : "The exact location of <strong>" + link(P.u, P.t) + "</strong> is still to be confirmed on the website." };
      }
      if (asksStage) return { r: "<strong>" + link(P.u, P.t) + "</strong> is currently <span class=\"tony__tag tony__tag--gold\">" + esc(P.g) + "</span>. " + esc(trim(P.sm || "", 260)) };
      return { r: "<strong>" + link(P.u, P.t) + "</strong><br><span class=\"tony__tag\">" + (sec ? esc(sec.t) : esc(P.s)) + "</span><span class=\"tony__tag tony__tag--gold\">" + esc(P.g) + "</span>" + (P.l && P.l !== "To be confirmed" ? '<span class="tony__tag">' + esc(P.l) + "</span>" : "") + "<br>" + esc(trim(P.sm || P.x, 340)) + "<br>" + link(P.u, "Open the project page →") };
    }

    // "What sector is solar in?" for topics that are not a named project
    if (asksSectorOf && sx) {
      if (sx.direct) { ctx.sector = sx.sector; return { r: "<strong>" + esc(sx.sector.t) + "</strong> is one of the BETP's priority sectors itself. " + link(sx.sector.u, "See the " + sx.sector.t + " page →") }; }
      ctx.sector = sx.sector;
      return { r: "I'd file <strong>" + esc(sx.via) + "</strong> under " + sectorWord(sx.sector) + ". " + link(sx.sector.u, "Open the sector page →") };
    }

    // Lists and counts: "which projects are in tourism", "how many projects in energy", "projects in Maun"
    if (sx && (asksList || asksCount)) {
      var s = sx.sector, ps = inSector(s.t); ctx.project = null;
      ctx.sector = s;
      if (!ps.length) return { r: "There are no projects listed under " + sectorWord(s) + " on the website yet. Read about the sector here: " + link(s.u, s.t + " →") };
      if (asksCount && !/\b(which|list|show)\b/.test(n)) return { r: sectorWord(s) + " has <strong>" + ps.length + "</strong> project" + (ps.length === 1 ? "" : "s") + " listed:" + list(ps.map(projectLine)) };
      return { r: pick(["Here are the projects under ", "These sit under ", "Found them. Under "]) + sectorWord(s) + ":" + list(ps.map(projectLine)) };
    }
    if (lc.length && (asksList || asksWhere || /\bin\b/.test(n))) {
      return { r: "Projects connected to that place:" + list(lc.slice(0, 8).map(projectLine)) };
    }
    return null;
  }

  /* ---------------------------------------------------- personality and small talk */
  var LANGS = [
    [/\b(dumela|dumelang|ke a leboga|o tsogile jang|le kae|ke teng|tsamaya sentle|go siame|rra|mma)\b/, function () { return "Dumela! Ke Tony. 🇧🇼 My Setswana is still a work in progress, so I can only answer in English for now. Go ahead and ask me anything about the BETP, and I'll do my best."; }],
    [/\b(bonjour|merci|salut|hola|gracias|bom dia|obrigado|hallo|dankie|guten tag|danke)\b/, function () { return "Hello, and thank you for visiting! I only speak English (and a little Setswana greeting) for now. Please ask me in English and I'll gladly help, or <a href=\"mailto:betpsecretariat@gov.bw\">email the Secretariat</a> if you prefer to write in another language."; }]
  ];
  function smallTalk(q) {
    var n = clean(q);
    for (var i = 0; i < LANGS.length; i++) if (LANGS[i][0].test(n)) return { r: LANGS[i][1]() };
    if (/^(hi|hello|hey|hiya|howdy|good (morning|afternoon|evening)|sup|yo)\b/.test(n) && n.split(" ").length <= 5)
      return { r: pick([daypart() + "! Tony here. What would you like to know about the BETP?", "Dumela! Good to see you. Ask me about sectors, projects, or how to get involved.", "Hello! I'm Tony, your BETP guide. Where shall we start?"]) };
    if (/\b(how are you|how r you|how is it going|how do you do)\b/.test(n)) return { r: pick(["Doing well, thanks for asking! Pretty excited about 186 projects, if I'm honest. What can I help you find?", "Can't complain! Every day I get to talk about building Botswana's economy. How can I help?"]) };
    if (/\b(thanks|thank you|thank u|dankie|ke a leboga|cheers|appreciate)\b/.test(n)) return { r: pick(["Ke a go amogela, you're welcome! Anything else on your mind?", "Happy to help! Ask away if there's more.", "Any time. That's what I'm here for."]) };
    if (/^(bye|goodbye|see you|cya|later|tsamaya sentle|go siame)\b/.test(n)) return { r: pick(["Go siame! Come back any time. Pula! 🌧️", "Take care, and thanks for visiting the BETP website. Pula!"]) };
    if (/\b(who are you|your name|are you (a )?(bot|human|ai|real|robot|person)|what are you)\b/.test(n)) return { r: "I'm Tony, the BETP website's resident guide. I'm a helper program, not a person, and I'm not a generative AI: I read this website's own pages and point you to the right one. For official decisions, the Secretariat is your best contact." };
    if (/\b(what can you do|help me|^help$|how do you work|what do you know|what should i ask|what can i ask)\b/.test(n))
      return { r: "Happy to show you. Try asking me things like:" + list(["<em>What sector is TEMCO Hospital in?</em>", "<em>Which projects are in Tourism?</em>", "<em>Where is the Maun Airport Expansion?</em>", "<em>How can financiers get involved?</em>", "<em>What are your opening hours?</em>"]) + "Plain language is fine. I can cope with typos too." };
    if (/\b(joke|funny|make me laugh)\b/.test(n)) return { r: "Why did the economy visit a therapist? Too many issues with diversification. 😄 Okay, back to what I do best: ask me about the BETP!" };
    if (/\b(you are|youre|you re) (smart|great|good|awesome|amazing|helpful|clever)\b|\bwell done\b|\bgood job\b/.test(n)) return { r: "That's kind of you! I'm only as good as the website I read from, so credit goes to the BETP team. 🙂" };
    if (/\b(useless|stupid|dumb|rubbish|terrible|bad bot|not helpful|wrong)\b/.test(n)) return { r: "Sorry I missed the mark. I'd like to do better. Try asking in different words, or reach the Secretariat directly at " + MAIL + " or " + '<a href="tel:+2673950387">(+267) 395 0387</a>.' };
    return null;
  }

  function intent(q) {
    var n = clean(q);
    var st = smallTalk(q);
    if (st) return st;
    if (/\b(facebook|social media|follow|updates|latest news|news|instagram|twitter|linkedin)\b/.test(n))
      return { r: "Our Facebook page is the best place for news, events and updates: <a href=\"" + FB + "\" target=\"_blank\" rel=\"noopener\">follow the BETP on Facebook</a>. The link is also in the footer of every page." };
    if (/^(more|tell me more|more details?|go on|explain( more)?|elaborate|and)\??$/.test(n) && last)
      return { r: "<strong>" + esc(last.t) + "</strong><br>" + esc(trim(last.x, 1100)) + "<br>" + link(last.u, "Open the full page →") };
    if (/\b(hours|open|opening|close|closing|weekend|holiday)\b/.test(n) && !/open (a|the) (account|business)/.test(n)) return { r: "<strong>Opening hours</strong><br>Monday to Friday: 08:00 - 17:00<br>Weekend and public holidays: Closed" };
    if (/\b(contact|phone|call|telephone|email|e-mail|address|reach|office|whatsapp)\b/.test(n) || /\bwhere (are you|is the secretariat|can i find you)\b/.test(n)) return { r: "<strong>Contact the BETP Secretariat</strong><br>Ministry of Finance, Government Enclave, Gaborone, Botswana<br>Telephone: <a href=\"tel:+2673950387\">(+267) 395 0387</a><br>Email: " + MAIL + "<br>You can also use the \"Send a message\" button in the footer." };
    if (/\b(sectors?)\b/.test(n) && /\b(list|which|what|how many|all|are there|priority|nine|ten)\b/.test(n) && !/\b(projects?|in|under)\b.*\b(sector)\b/.test(n.replace(/what sectors? (are|is)/, ""))) {
      var names = sectors();
      return { r: "The BETP works across <strong>" + names.length + "</strong> priority sectors:" + list(names.map(function (d) { return link(d.u, d.t); })) + link("sectors/index.html", "See all sectors →") };
    }
    if (/\b(financier|financiers|invest|investor|investors|lender|lenders|fund|funding|finance|financing|capital)\b/.test(n) && /\b(engage|how|apply|accredit|join|register|form|want|can|involved)\b/.test(n))
      return { r: "Capital owners (organisations investing or lending from their own balance sheet, or from funds under a binding mandate) complete the " + link("financier-form.html", "Financier Information Form") + " and provide evidence of funds. The BETP and BITC then carry out a joint KYC screening and due diligence. Intermediaries engage project owners directly. The BETP does not directly finance projects." };
    if (/\b(jobs|employment|p514|514|billion|how many projects|186|512|targets?|reforms?)\b/.test(n))
      return { r: "By 2036 the BETP is targeting <strong>P514 billion</strong> in investment and <strong>512,000 jobs</strong>, through <strong>186 projects and initiatives</strong> and <strong>32 legal and regulatory reforms</strong>. " + link("about.html", "More about the BETP") + "." };
    if (/(not|no longer|isnt|stalled|stuck|delayed|removed|dropped).*(progress|moving|engag|criteria)|status.*(review|change)|project.*(removed|dropped)/.test(n))
      return { r: "The portfolio is reviewed periodically. Where a project is no longer progressing, not engaging, or no longer meets the criteria, its status may be reviewed in consultation with the project owner. " + link("faq.html#q13", "Read the FAQ") + "." };
    return null;
  }

  /* ------------------------------------------------------------ general search */
  var GENERIC = ["project", "projects", "betp", "programme", "program", "botswana", "happens", "happen", "need", "know", "want", "get", "sector", "sectors"];
  var DF = null;
  function df(s) {
    if (!DF) DF = {};
    if (DF[s] === undefined) {
      var c = 0;
      DATA.forEach(function (d) { if (norm(d.t + " " + d.x).indexOf(s) >= 0) c++; });
      DF[s] = c;
    }
    return DF[s];
  }
  function expand(toks) {
    var out = [];
    toks.forEach(function (k) { k = fix(k); out.push(k); if (SYN[k] && out.indexOf(SYN[k]) < 0) out.push(SYN[k]); });
    return out;
  }
  function search(q) {
    var all = clean(q).split(/[^a-z0-9]+/).filter(function (t) { return t.length > 1 && STOP.indexOf(t) < 0; });
    var toks = all.filter(function (t) { return GENERIC.indexOf(t) < 0; });
    if (!toks.length) toks = all;
    toks = expand(toks);
    if (!toks.length) return [];
    var out = [];
    DATA.forEach(function (d) {
      var t = norm(d.t), x = norm(d.x), score = 0, hits = 0, total = 0;
      toks.forEach(function (k) {
        var s = stem(k);
        var w = Math.log((DATA.length + 1) / (df(s) + 1)) + 1;   // rarer words count for more
        total += w;
        var inT = t.indexOf(s) >= 0, inX = x.indexOf(s) >= 0;
        if (inT || inX) { hits += w; score += w * (inT ? 4 : 1); }
      });
      if (!hits) return;
      score *= hits / total;                       // reward covering more of the question
      if (d.k === "FAQ") score *= 1.4;             // FAQs are written as direct answers
      if (d.k === "Home") score *= 0.7;
      out.push({ d: d, s: score });
    });
    out.sort(function (a, b) { return b.s - a.s; });
    return out;
  }

  function notFound(q, res) {
    var near = (res || []).slice(0, 2).filter(function (r) { return r.s >= 1.2; });
    var html = pick(["Hmm, I couldn't find that on the website, and I'd rather say so than guess.", "I looked, but that doesn't seem to be on the website."]);
    if (near.length) html += " Did you mean: " + near.map(function (r) { return link(r.d.u, r.d.t); }).join(" or ") + "?";
    html += "<br>You could try different words (for example <em>What sector is TEMCO Hospital in?</em>), browse the " + link("faq.html", "FAQs") + ", or email " + MAIL + " and the Secretariat will help. Our <a href=\"" + FB + "\" target=\"_blank\" rel=\"noopener\">Facebook page</a> also has the latest news.";
    return html;
  }

  function answer(q) {
    var u = understand(q);
    if (u) { if (u.s) ctx.sector = u.s; return u.r; }
    var i = intent(q);
    if (i) return i.r;
    var res = search(q);
    if (!res.length || res[0].s < 2.5) return notFound(q, res);
    var top = res[0].d, body;
    last = top;
    if (top.k === "Project") ctx.project = top;
    if (top.k === "FAQ") body = "<strong>" + esc(top.t) + "</strong><br>" + esc(trim(top.x, 520));
    else if (top.k === "Project") body = "<strong>" + esc(top.t) + "</strong><br>" + esc(trim(top.x, 360));
    else if (top.k === "Sector") body = "<strong>" + esc(top.t) + "</strong><br>" + esc(trim(top.x, 420));
    else body = "<strong>" + esc(top.t) + "</strong><br>" + esc(trim(top.x, 300));
    var more = res.slice(1, 4).filter(function (r) { return r.s >= 2.5 && r.d.u !== top.u; });
    var html = pick(["Here's what I found.<br>", "Good question. This should help.<br>", "Got it. The site says:<br>"]) + body + "<br>" + link(top.u, "Read more on this page →") + ' <span class="tony__hint">(or type \u201cmore\u201d)</span>';
    if (more.length) html += '<div class="tony__more">Related: ' + more.map(function (r) { return link(r.d.u, r.d.t); }).join(" · ") + "</div>";
    return html;
  }

  /* ------------------------------------------------------------------ chat UI */
  function add(who, html) {
    var m = document.createElement("div");
    m.className = "tony__msg tony__msg--" + who;
    m.innerHTML = html;
    log.appendChild(m);
    log.scrollTop = log.scrollHeight;
    return m;
  }

  function ask(q) {
    q = q.trim();
    if (!q) return;
    add("me", esc(q));
    root.classList.add("is-reading");
    input.value = "";
    var typing = add("bot", '<span class="tony__dots"><i></i><i></i><i></i></span>');
    var html = answer(q);
    var wait = Math.min(1000, 420 + html.length * 0.8);   // a short, natural pause
    setTimeout(function () { typing.innerHTML = html; log.scrollTop = log.scrollHeight; }, wait);
  }

  function build() {
    root = document.createElement("div");
    root.className = "tony";
    root.innerHTML =
      '<button type="button" class="tony__launch" aria-expanded="false" aria-controls="tonyPanel"><span class="tony__avatar" aria-hidden="true">T</span><span class="tony__launch-text">Ask Tony</span></button>' +
      '<section class="tony__panel" id="tonyPanel" role="dialog" aria-label="Chat with Tony" hidden>' +
      '<header class="tony__head"><span class="tony__avatar" aria-hidden="true">T</span><div><strong>Tony</strong><small>Your friendly BETP guide</small></div><button type="button" class="tony__topics" aria-label="Show suggested questions">Topics</button><button type="button" class="tony__close" aria-label="Close chat">&times;</button></header>' +
      '<div class="tony__log" aria-live="polite"></div>' +
      '<div class="tony__chips"></div>' +
      '<form class="tony__form"><input type="text" placeholder="Ask in plain words, e.g. what sector is…" aria-label="Your question" autocomplete="off" /><button type="submit" aria-label="Send">&#10148;</button></form>' +
      '<p class="tony__note">Tony answers from this website only and is not official advice.</p></section>';
    document.body.appendChild(root);
    panel = root.querySelector(".tony__panel");
    log = root.querySelector(".tony__log");
    input = root.querySelector("input");
    launcher = root.querySelector(".tony__launch");
    var chips = root.querySelector(".tony__chips");
    CHIPS.forEach(function (c) {
      var b = document.createElement("button");
      b.type = "button"; b.textContent = c;
      b.addEventListener("click", function () { ask(c); });
      chips.appendChild(b);
    });
    root.querySelector(".tony__topics").addEventListener("click", function () { root.classList.remove("is-reading"); });
    launcher.addEventListener("click", toggle);
    root.querySelector(".tony__close").addEventListener("click", toggle);
    root.querySelector("form").addEventListener("submit", function (e) { e.preventDefault(); ask(input.value); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && opened) toggle(); });
  }

  function toggle() {
    opened = !opened;
    panel.hidden = !opened;
    root.classList.toggle("is-open", opened);
    launcher.setAttribute("aria-expanded", String(opened));
    if (opened) {
      if (!log.children.length) add("bot", "Dumela! " + daypart() + ", I'm <strong>Tony</strong>, your guide to the BETP. 👋<br>What would you like to know?");
      input.focus();
    } else launcher.focus();
  }

  document.addEventListener("DOMContentLoaded", build);
})();
