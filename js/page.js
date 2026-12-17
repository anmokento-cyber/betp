// Shared behaviour for sector and project pages
document.addEventListener("DOMContentLoaded", () => {

  // Resources dropdown (click/tap + Escape)
  document.querySelectorAll(".nav__dd").forEach((dd) => {
    const btn = dd.querySelector(".nav__dd-btn");
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const open = dd.classList.toggle("is-open");
      btn.setAttribute("aria-expanded", String(open));
    });
    document.addEventListener("click", (e) => { if (!dd.contains(e.target)) { dd.classList.remove("is-open"); btn.setAttribute("aria-expanded", "false"); } });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") { dd.classList.remove("is-open"); btn.setAttribute("aria-expanded", "false"); } });
  });

  // FAQ: filter by tag, expand/collapse all
  const tags = document.getElementById("faqTags");
  if (tags) {
    const items = [...document.querySelectorAll("#faqList .qa")];
    const tbtn = document.getElementById("faqToggle");
    const empty = document.getElementById("faqEmpty");
    const apply = (tag) => {
      tags.querySelectorAll(".chip").forEach((c) => c.classList.toggle("is-active", c.dataset.tag === tag));
      items.forEach((q) => { q.hidden = !(tag === "all" || q.dataset.tag === tag); });
      empty.hidden = items.some((q) => !q.hidden);
      sync();
    };
    const sync = () => {
      const vis = items.filter((q) => !q.hidden);
      tbtn.textContent = vis.length && vis.every((q) => q.open) ? "Collapse all" : "Expand all";
    };
    tags.addEventListener("click", (e) => { const c = e.target.closest(".chip"); if (c) apply(c.dataset.tag); });
    tbtn.addEventListener("click", () => {
      const vis = items.filter((q) => !q.hidden);
      const openAll = !vis.every((q) => q.open);
      vis.forEach((q) => { q.open = openAll; });
      sync();
    });
    items.forEach((q) => q.addEventListener("toggle", sync));
    if (location.hash && /^#q\d+$/.test(location.hash)) {
      const t = document.querySelector(location.hash);
      if (t) { t.open = true; setTimeout(() => t.scrollIntoView({ block: "start" }), 50); }
    }
  }
  // FAQ: ask a question (opens the visitor's email app, addressed to the Secretariat)
  const ask = document.getElementById("askForm");
  if (ask) {
    const st = document.getElementById("askStatus");
    ask.addEventListener("submit", (e) => {
      e.preventDefault();
      const d = Object.fromEntries(new FormData(ask));
      if (!d.name.trim() || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(d.email) || !d.question.trim()) {
        st.textContent = "Please enter your name, a valid email and your question."; st.className = "askform__status is-error"; return;
      }
      const body = `${d.question.trim()}\n\nFrom: ${d.name.trim()} (${d.who})\nReply to: ${d.email.trim()}`;
      location.href = "mailto:betpsecretariat@gov.bw?subject=" + encodeURIComponent("BETP FAQ question") + "&body=" + encodeURIComponent(body);
      st.textContent = "Your email app should open with your question ready to send. If it does not, email betpsecretariat@gov.bw directly."; st.className = "askform__status";
    });
  }

  const y = document.getElementById("year");
  if (y) y.textContent = new Date().getFullYear();

  const header = document.getElementById("header");
  const onScroll = () => header.classList.toggle("is-scrolled", window.scrollY > 10);
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  const nav = document.getElementById("nav");
  const toggle = document.getElementById("navToggle");
  toggle.addEventListener("click", () => {
    const open = nav.classList.toggle("is-open");
    toggle.setAttribute("aria-expanded", String(open));
  });

  // Projects directory: filter by sector (supports ?sector=slug)
  const filter = document.getElementById("pfilter");
  if (filter) {
    const chips = filter.querySelectorAll(".chip");
    const cards = document.querySelectorAll("#pgrid .pcard");
    const apply = (slug) => {
      chips.forEach((c) => c.classList.toggle("is-active", c.dataset.sector === slug));
      cards.forEach((c) => { c.hidden = !(slug === "all" || c.dataset.sector === slug); });
    };
    chips.forEach((c) => c.addEventListener("click", () => apply(c.dataset.sector)));
    const wanted = new URLSearchParams(location.search).get("sector");
    if (wanted && [...chips].some((c) => c.dataset.sector === wanted)) apply(wanted);
  }
});
