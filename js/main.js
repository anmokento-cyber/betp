// BETP website interactions (home page and pages built from the home sections)
document.addEventListener("DOMContentLoaded", () => {

  // ---- Dropdown menus (click/tap + Escape; hover is handled in CSS) ----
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

  // ---- Footer year ----
  const yr = document.getElementById("year");
  if (yr) yr.textContent = new Date().getFullYear();

  // ---- Sticky header shadow ----
  const header = document.getElementById("header");
  const onScroll = () => header.classList.toggle("is-scrolled", window.scrollY > 10);
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  // ---- Mobile menu ----
  const nav = document.getElementById("nav");
  const toggle = document.getElementById("navToggle");
  toggle.addEventListener("click", () => {
    const open = nav.classList.toggle("is-open");
    toggle.setAttribute("aria-expanded", String(open));
  });
  nav.querySelectorAll("a").forEach((a) =>
    a.addEventListener("click", () => {
      nav.classList.remove("is-open");
      toggle.setAttribute("aria-expanded", "false");
    })
  );

  // ---- Hero slider (home page) ----
  const slides = document.querySelectorAll(".slide");
  if (slides.length) {
    const dots = document.querySelectorAll(".dot");
    const photos = document.querySelectorAll(".hero__photo");
    let current = 0, timer;
    const show = (i) => {
      slides[current].classList.remove("is-active");
      dots[current].classList.remove("is-active");
      if (photos[current]) photos[current].classList.remove("is-active");
      current = (i + slides.length) % slides.length;
      slides[current].classList.add("is-active");
      dots[current].classList.add("is-active");
      if (photos[current]) photos[current].classList.add("is-active");
    };
    const start = () => { timer = setInterval(() => show(current + 1), 7000); };
    dots.forEach((dot, i) => dot.addEventListener("click", () => { clearInterval(timer); show(i); start(); }));
    start();
  }

  // ---- Scroll reveal ----
  const revealObserver = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          revealObserver.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.12 }
  );
  document.querySelectorAll(".reveal").forEach((el) => revealObserver.observe(el));

  // ---- Animated counters ----
  const format = (n) => n.toLocaleString("en-US");
  const animateCount = (el) => {
    const target = Number(el.dataset.count);
    const prefix = el.dataset.prefix || "";
    const suffix = el.dataset.suffix || "";
    const duration = 1600;
    const startTime = performance.now();
    const step = (now) => {
      const t = Math.min((now - startTime) / duration, 1);
      const eased = 1 - Math.pow(1 - t, 3);
      el.textContent = prefix + format(Math.round(target * eased)) + suffix;
      if (t < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };
  const countObserver = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          animateCount(entry.target);
          countObserver.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.5 }
  );
  document.querySelectorAll("[data-count]").forEach((el) => countObserver.observe(el));

  // ---- Sector filter (sectors page) ----
  const filters = document.querySelectorAll(".filter");
  const cards = document.querySelectorAll(".card");
  filters.forEach((btn) =>
    btn.addEventListener("click", () => {
      filters.forEach((b) => b.classList.remove("is-active"));
      btn.classList.add("is-active");
      const f = btn.dataset.filter;
      cards.forEach((card) => {
        const match = f === "all" || card.dataset.group === f;
        card.classList.toggle("is-hidden", !match);
        if (match) card.classList.add("is-visible");
      });
    })
  );
});
