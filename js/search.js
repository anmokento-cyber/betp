// Site search: an inline box in the header that expands when its icon is clicked.
// Searches js/search-index.js (built by tools/build_pages.py).
(function () {
  var BASE = (function () {
    var s = document.currentScript && document.currentScript.src;
    return s ? s.replace(/js\/search\.js(\?.*)?$/, "") : "";
  })();
  var DATA = window.BETP_INDEX || [];
  var KINDS = ["Sector", "Project", "FAQ", "Resources", "Home"];
  var box, input, btn, panel, results = [], active = -1;

  function esc(s) { return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
  function norm(s) { return s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); }

  function search(q) {
    var toks = norm(q).split(/\s+/).filter(Boolean);
    if (!toks.length) return [];
    var out = [];
    DATA.forEach(function (d) {
      var t = norm(d.t), x = norm(d.x), score = 0, ok = true;
      for (var i = 0; i < toks.length; i++) {
        var k = toks[i], inT = t.indexOf(k), inX = x.indexOf(k);
        if (inT < 0 && inX < 0) { ok = false; break; }
        score += inT === 0 ? 12 : inT > 0 ? 8 : 0;
        score += inX >= 0 ? 2 : 0;
      }
      if (!ok) return;
      if (t === norm(q).trim()) score += 20;
      score -= KINDS.indexOf(d.k) * 0.1;
      out.push({ d: d, s: score, first: toks[0] });
    });
    out.sort(function (a, b) { return b.s - a.s; });
    return out.slice(0, 12);
  }
  function snippet(text, tok) {
    var i = norm(text).indexOf(tok);
    if (i < 0) return text.slice(0, 110) + (text.length > 110 ? "…" : "");
    var a = Math.max(0, i - 40), b = Math.min(text.length, i + 80);
    return (a ? "…" : "") + text.slice(a, b) + (b < text.length ? "…" : "");
  }
  function mark(s, q) {
    var out = esc(s);
    norm(q).split(/\s+/).filter(Boolean).forEach(function (t) {
      out = out.replace(new RegExp("(" + t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "ig"), "<mark>$1</mark>");
    });
    return out;
  }

  function render() {
    var q = input.value.trim();
    active = -1;
    if (!q) { panel.hidden = true; panel.innerHTML = ""; box.classList.remove("has-text"); return; }
    box.classList.add("has-text");
    results = search(q);
    panel.hidden = false;
    if (!results.length) { panel.innerHTML = '<p class="hs-empty">No results for “' + esc(q) + '”. Try a different word, or browse the <a href="' + BASE + 'faq.html">FAQs</a>.</p>'; return; }
    panel.innerHTML = '<p class="hs-count" role="status">' + results.length + " result" + (results.length === 1 ? "" : "s") + "</p><ul>" +
      results.map(function (r, i) {
        return '<li id="hs' + i + '"><a href="' + BASE + r.d.u + '"><span class="hs-kind">' + esc(r.d.k) + '</span><span class="hs-title">' + mark(r.d.t, q) + '</span><span class="hs-snip">' + mark(snippet(r.d.x, r.first), q) + "</span></a></li>";
      }).join("") + "</ul>";
  }
  function setActive(i) {
    var items = panel.querySelectorAll("li");
    if (!items.length) return;
    active = (i + items.length) % items.length;
    items.forEach(function (li, n) { li.classList.toggle("is-active", n === active); });
    items[active].scrollIntoView({ block: "nearest" });
  }
  function open() {
    box.classList.add("is-open");
    btn.setAttribute("aria-expanded", "true");
    input.tabIndex = 0;
    setTimeout(function () { input.focus(); input.select(); }, 30);
    if (input.value) render();
  }
  function close(refocus) {
    box.classList.remove("is-open");
    btn.setAttribute("aria-expanded", "false");
    input.tabIndex = -1;
    panel.hidden = true;
    box.classList.remove("has-text");
    if (refocus) btn.focus();
  }

  document.addEventListener("DOMContentLoaded", function () {
    box = document.getElementById("hsearch");
    if (!box) return;
    input = document.getElementById("searchInput");
    btn = document.getElementById("searchBtn");
    panel = document.getElementById("searchResults");
    input.tabIndex = -1;
    btn.addEventListener("click", function () {
      if (!box.classList.contains("is-open")) open();
      else if (input.value.trim()) render(); // icon doubles as "search" when text is typed
      else close(false);
    });
    input.addEventListener("input", render);
    input.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown") { e.preventDefault(); setActive(active + 1); }
      else if (e.key === "ArrowUp") { e.preventDefault(); setActive(active - 1); }
      else if (e.key === "Enter") {
        var a = panel.querySelector("li.is-active a") || panel.querySelector("a");
        if (a) { e.preventDefault(); window.location.href = a.href; }
      }
    });
    document.addEventListener("mousedown", function (e) { if (box.classList.contains("is-open") && !box.contains(e.target)) close(false); });
  });
  document.addEventListener("keydown", function (e) {
    if (!box) return;
    var tag = (document.activeElement && document.activeElement.tagName) || "";
    var typing = /INPUT|TEXTAREA|SELECT/.test(tag) || (document.activeElement && document.activeElement.isContentEditable);
    if ((e.key === "/" && !typing) || ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k")) { e.preventDefault(); open(); }
    else if (e.key === "Escape" && box.classList.contains("is-open")) close(true);
  });
})();
