// Financier Information Form: multi-step, validated, no backend by default.
// To receive submissions, set ENDPOINT to a secure server URL that accepts multipart/form-data.
const ENDPOINT = "";

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("ff");
  if (!form) return;
  const pages = [...form.querySelectorAll(".ff__page")];
  const steps = [...form.querySelectorAll(".ff__steps li")];
  const alertBox = document.getElementById("ffAlert");
  let cur = 0;
  const MAX = 10 * 1024 * 1024;
  const OKEXT = ["pdf", "png", "jpg", "jpeg", "doc", "docx"];
  const files = { passport: [], supporting_docs: [] };

  document.getElementById("established").max = new Date().toISOString().slice(0, 10);

  const show = (n) => {
    cur = n;
    pages.forEach((p, i) => p.classList.toggle("is-active", i === n));
    steps.forEach((s, i) => { s.classList.toggle("is-active", i === n); s.classList.toggle("is-done", i < n); });
    alertBox.hidden = true;
    form.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  // ---- multi-select sectors
  const ms = document.getElementById("ms");
  const msBtn = ms.querySelector(".ms__btn"), msPanel = ms.querySelector(".ms__panel"), msTags = ms.querySelector(".ms__tags");
  const msRender = () => {
    const v = [...msPanel.querySelectorAll("input:checked")].map((i) => i.value);
    msTags.innerHTML = v.length ? v.map((x) => `<span class="ms__tag">${x}</span>`).join("") : "<em>Select sectors</em>";
  };
  const msSet = (open) => { msPanel.hidden = !open; msBtn.setAttribute("aria-expanded", String(open)); };
  msBtn.addEventListener("click", () => msSet(msPanel.hidden));
  msPanel.addEventListener("change", msRender);
  document.addEventListener("click", (e) => { if (!ms.contains(e.target)) msSet(false); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") msSet(false); });

  // ---- intermediary notice
  const interNote = document.getElementById("interNote"), interWrap = document.getElementById("interWrap");
  form.addEventListener("change", (e) => {
    if (e.target.name === "role") {
      const inter = e.target.value === "Intermediary/Broker";
      interNote.hidden = !inter; interWrap.hidden = !inter;
    }
  });

  // ---- file drop zones
  document.querySelectorAll(".drop").forEach((drop) => {
    const name = drop.dataset.name, input = drop.querySelector("input"), list = drop.querySelector(".drop__list");
    const multi = input.multiple;
    const render = () => {
      list.innerHTML = "";
      files[name].forEach((f, i) => {
        const li = document.createElement("li");
        li.textContent = `${f.name} (${(f.size / 1048576).toFixed(1)} MB)`;
        const b = document.createElement("button");
        b.type = "button"; b.setAttribute("aria-label", `Remove ${f.name}`); b.innerHTML = "&times;";
        b.addEventListener("click", () => { files[name].splice(i, 1); render(); });
        li.appendChild(b); list.appendChild(li);
      });
    };
    const add = (fl) => {
      const bad = [];
      [...fl].forEach((f) => {
        const ext = f.name.split(".").pop().toLowerCase();
        if (!OKEXT.includes(ext)) bad.push(`${f.name}: file type not accepted`);
        else if (f.size > MAX) bad.push(`${f.name}: larger than 10 MB`);
        else if (multi) files[name].push(f); else files[name] = [f];
      });
      render();
      drop.classList.toggle("is-invalid", bad.length > 0);
      drop.parentNode.querySelectorAll(".ff__err").forEach((n) => n.remove());
      if (bad.length) { const p = document.createElement("p"); p.className = "ff__err"; p.textContent = bad.join("; "); drop.after(p); }
    };
    input.addEventListener("change", () => { add(input.files); input.value = ""; });
    ["dragenter", "dragover"].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.add("is-over"); }));
    ["dragleave", "drop"].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.remove("is-over"); }));
    drop.addEventListener("drop", (e) => add(e.dataTransfer.files));
  });

  // ---- validation
  const clearErr = (page) => {
    page.querySelectorAll(".ff__err").forEach((n) => n.remove());
    page.querySelectorAll(".is-invalid").forEach((n) => n.classList.remove("is-invalid"));
  };
  const flag = (el, msg) => {
    const host = el.closest(".ff__ctl") || el.parentNode;
    el.classList.add("is-invalid");
    if (!host.querySelector(".ff__err")) { const p = document.createElement("p"); p.className = "ff__err"; p.textContent = msg; host.appendChild(p); }
    return el;
  };
  const validate = (n) => {
    const page = pages[n]; clearErr(page);
    let first = null; const bad = (el, msg) => { const f = flag(el, msg); first = first || f; };
    page.querySelectorAll("input:not([type=checkbox]):not([type=radio]):not([type=file]), select, textarea").forEach((el) => {
      if (el.closest("[hidden]")) return;
      if (el.required && !el.value.trim()) return bad(el, "This field is required.");
      if (el.type === "email" && el.value && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(el.value)) bad(el, "Enter a valid email address.");
      if (el.type === "url" && el.value && !el.checkValidity()) bad(el, "Enter a full web address, e.g. https://example.com");
      if (el.type === "number" && el.value !== "" && !el.checkValidity()) bad(el, "Enter a valid number.");
      if (el.type === "date" && el.value && el.value > el.max) bad(el, "Date cannot be in the future.");
    });
    if (n === 1 && !files.passport.length) bad(page.querySelector(".drop[data-name=passport]"), "Please upload a passport copy.");
    if (n === 2) {
      if (!page.querySelector("[name=financing_type]:checked")) bad(page.querySelector(".checks"), "Select at least one type of financing.");
      if (!msPanel.querySelector("input:checked")) bad(ms, "Select at least one sector.");
      ["guarantee", "role"].forEach((g) => { if (!page.querySelector(`[name=${g}]:checked`)) bad(page.querySelector(`.opts[data-group=${g}]`), "Please choose an option."); });
      const mn = parseFloat(document.getElementById("minDeal").value), mx = parseFloat(document.getElementById("maxDeal").value);
      if (!isNaN(mn) && !isNaN(mx) && mx < mn) bad(document.getElementById("maxDeal"), "Maximum deal size must be at least the minimum.");
      const us = document.getElementById("ultimateSource");
      if (page.querySelector("[name=role]:checked")?.value === "Intermediary/Broker" && !us.value.trim()) bad(us, "Please name the ultimate source of capital.");
    }
    if (n === 3) {
      if (!files.supporting_docs.length) bad(page.querySelector(".drop[data-name=supporting_docs]"), "Please upload at least one supporting document.");
      const c = document.getElementById("confirm");
      if (!c.checked) bad(c, "Please confirm before submitting.");
    }
    if (first) {
      alertBox.textContent = "Please correct the highlighted fields to continue.";
      alertBox.hidden = false;
      first.scrollIntoView({ behavior: "smooth", block: "center" });
      if (first.focus) first.focus({ preventScroll: true });
      return false;
    }
    alertBox.hidden = true; return true;
  };

  form.addEventListener("click", (e) => {
    if (e.target.closest("[data-next]") && validate(cur)) show(cur + 1);
    else if (e.target.closest("[data-back]")) show(cur - 1);
  });

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    for (let i = 0; i < pages.length; i++) if (!validate(i)) { if (i !== cur) show(i); validate(i); return; }
    const done = document.getElementById("ffDone");
    const finish = (html) => { form.hidden = true; done.innerHTML = html; done.hidden = false; done.scrollIntoView({ behavior: "smooth", block: "start" }); done.focus(); };
    if (!ENDPOINT) {
      finish('<div class="tick">i</div><h2>Preview only: nothing was sent</h2><p>This form is not yet connected to a secure server, so your details and documents have <strong>not</strong> been submitted. Please email <a href="mailto:betpsecretariat@gov.bw">betpsecretariat@gov.bw</a> or call <a href="tel:+2673950387">(+267) 395 0387</a>.</p>');
      return;
    }
    const fd = new FormData(form);
    fd.delete("passport"); fd.delete("supporting_docs");
    msPanel.querySelectorAll("input:checked").forEach((i) => fd.append("sectors", i.value));
    files.passport.forEach((f) => fd.append("passport", f));
    files.supporting_docs.forEach((f) => fd.append("supporting_docs", f));
    const btn = form.querySelector("[type=submit]"); btn.disabled = true; btn.textContent = "Submitting...";
    try {
      const r = await fetch(ENDPOINT, { method: "POST", body: fd });
      if (!r.ok) throw new Error(r.status);
      finish('<div class="tick">&#10003;</div><h2>Thank you</h2><p>Your Financier Information Form has been received. The BETP Secretariat and BITC will be in touch after KYC screening.</p>');
    } catch (err) {
      btn.disabled = false; btn.innerHTML = "Submit Form &rarr;";
      alertBox.textContent = "We could not submit the form. Please try again, or email betpsecretariat@gov.bw.";
      alertBox.hidden = false;
    }
  });
});
