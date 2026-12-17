// BETP Year One slideshow and lightbox
document.addEventListener("DOMContentLoaded", () => {
  if (!document.getElementById("yoTrack")) return;
  // ---- Year One gallery: slideshow (one slide at a time, autoplay, arrows, dots, thumbnails) ----
  const track = document.getElementById("yoTrack");
  const playBtn = document.getElementById("yoPlay");
  const slidesEl = document.getElementById("yoSlides");
  const dotsEl = document.getElementById("yoDots");
  const bar = document.getElementById("yoBar");
  const stage = document.getElementById("yoStage");
  const yoItems = [...track.querySelectorAll(".yo-item")];
  const data = yoItems.map((it) => ({
    src: it.querySelector("img").src,
    alt: it.querySelector("img").alt,
    tag: it.querySelector(".yo-tag").textContent,
    title: it.querySelector("figcaption strong").textContent,
  }));
  data.forEach((d, i) => {
    const im = document.createElement("img");
    im.src = d.src; im.alt = d.alt; im.loading = i < 2 ? "eager" : "lazy"; im.draggable = false;
    slidesEl.appendChild(im);
    const dot = document.createElement("i"); dotsEl.appendChild(dot);
  });
  const slideImgs = [...slidesEl.children], yoDots = [...dotsEl.children];
  const INTERVAL = 5000;
  let cur = -1, userPaused = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let hoverPaused = false, inView = false, yoTimer = null;

  const goto = (n, fromUser) => {
    n = (n + data.length) % data.length;
    cur = n;
    slideImgs.forEach((im, i) => im.classList.toggle("is-active", i === n));
    yoDots.forEach((d, i) => d.classList.toggle("is-active", i === n));
    yoItems.forEach((it, i) => it.classList.toggle("is-current", i === n));
    document.getElementById("yoTag").textContent = data[n].tag;
    document.getElementById("yoTitle").textContent = data[n].title;
    document.getElementById("yoCount").textContent = `Slide ${n + 1} of ${data.length}`;
    // keep the active thumbnail in view (scroll the strip only, not the page)
    const it = yoItems[n];
    track.scrollTo({ left: it.offsetLeft - (track.clientWidth - it.offsetWidth) / 2, behavior: "smooth" });
    bar.style.animation = "none"; void bar.offsetWidth; bar.style.animation = "";
    if (fromUser) restart();
  };
  const running = () => !userPaused && !hoverPaused && inView && !(lightbox && !lightbox.hidden) && !document.hidden;
  const restart = () => { clearInterval(yoTimer); yoTimer = setInterval(() => { if (running()) goto(cur + 1); }, INTERVAL); bar.style.animation = "none"; void bar.offsetWidth; bar.style.animation = ""; };
  const syncPlay = () => {
    stage.classList.toggle("is-paused", userPaused || hoverPaused);
    playBtn.innerHTML = userPaused ? "&#9654;" : "&#10073;&#10073;";
    playBtn.setAttribute("aria-pressed", String(userPaused));
    playBtn.setAttribute("aria-label", userPaused ? "Play slideshow" : "Pause slideshow");
  };
  goto(0); syncPlay(); restart();

  playBtn.addEventListener("click", () => { userPaused = !userPaused; syncPlay(); restart(); });
  document.getElementById("yoPrev").addEventListener("click", () => goto(cur - 1, true));
  document.getElementById("yoNext").addEventListener("click", () => goto(cur + 1, true));
  yoDots.forEach((d, i) => d.addEventListener("click", () => goto(i, true)));
  document.getElementById("yoOpen").addEventListener("click", () => thumbsOpen(cur));
  slidesEl.addEventListener("click", () => thumbsOpen(cur));
  const hold = (v) => { hoverPaused = v; syncPlay(); if (!v) restart(); };
  stage.addEventListener("mouseenter", () => hold(true));
  stage.addEventListener("mouseleave", () => hold(false));
  stage.addEventListener("focusin", () => hold(true));
  stage.addEventListener("focusout", () => hold(false));
  stage.addEventListener("keydown", (e) => {
    if (e.key === "ArrowLeft") goto(cur - 1, true);
    if (e.key === "ArrowRight") goto(cur + 1, true);
  });
  // swipe on the stage
  let sx = null;
  slidesEl.addEventListener("touchstart", (e) => { sx = e.touches[0].clientX; }, { passive: true });
  slidesEl.addEventListener("touchend", (e) => {
    if (sx === null) return;
    const dx = e.changedTouches[0].clientX - sx; sx = null;
    if (Math.abs(dx) > 40) goto(cur + (dx < 0 ? 1 : -1), true);
  });
  if ("IntersectionObserver" in window) {
    new IntersectionObserver((en) => { inView = en[0].isIntersecting; }, { threshold: 0.25 }).observe(stage);
  } else { inView = true; }
  // thumbnails: click jumps the stage (instead of opening the lightbox directly)
  yoItems.forEach((it, i) => {
    it.querySelector(".yo-thumb").addEventListener("click", (e) => { e.stopImmediatePropagation(); goto(i, true); }, true);
  });

  // ---- Year One gallery: lightbox ----
  const thumbs = [...document.querySelectorAll(".yo-thumb")];
  const lightbox = document.getElementById("lightbox");
  const lbImg = document.getElementById("lbImg");
  const lbCaption = document.getElementById("lbCaption");
  let lbIndex = 0;
  let lastFocus = null;

  const showSlide = (i) => {
    lbIndex = (i + thumbs.length) % thumbs.length;
    const img = thumbs[lbIndex].querySelector("img");
    lbImg.src = img.src;
    lbImg.alt = img.alt;
    lbCaption.textContent = `${lbIndex + 1} / ${thumbs.length}  ·  ${img.alt}`;
  };
  const openLightbox = (i) => {
    lastFocus = document.activeElement;
    showSlide(i);
    lightbox.hidden = false;
    document.body.classList.add("no-scroll");
    document.getElementById("lbClose").focus();
  };
  const closeLightbox = () => {
    lightbox.hidden = true;
    document.body.classList.remove("no-scroll");
    if (lastFocus) lastFocus.focus();
  };

  const thumbsOpen = (i) => openLightbox(i);
  document.getElementById("lbClose").addEventListener("click", closeLightbox);
  document.getElementById("lbPrev").addEventListener("click", () => showSlide(lbIndex - 1));
  document.getElementById("lbNext").addEventListener("click", () => showSlide(lbIndex + 1));
  lightbox.addEventListener("click", (e) => { if (e.target === lightbox) closeLightbox(); });
  lightbox.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeLightbox();
    if (e.key === "ArrowLeft") showSlide(lbIndex - 1);
    if (e.key === "ArrowRight") showSlide(lbIndex + 1);
  });

  // Swipe support on phones
  let touchX = null;
  lightbox.addEventListener("touchstart", (e) => { touchX = e.touches[0].clientX; }, { passive: true });
  lightbox.addEventListener("touchend", (e) => {
    if (touchX === null) return;
    const dx = e.changedTouches[0].clientX - touchX;
    if (Math.abs(dx) > 50) showSlide(lbIndex + (dx < 0 ? 1 : -1));
    touchX = null;
  });
});
