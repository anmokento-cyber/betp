// Shared site behaviour: contact message window (opened from the footer "Send a message" button)
(function () {
  var modal, form, status, lastFocus;

  function build() {
    modal = document.createElement("div");
    modal.className = "cm";
    modal.hidden = true;
    modal.innerHTML =
      '<div class="cm__box" role="dialog" aria-modal="true" aria-labelledby="cmTitle">' +
      '<button type="button" class="cm__close" aria-label="Close">&times;</button>' +
      '<p class="eyebrow eyebrow--dark">Contact us</p><h2 id="cmTitle">Talk to the BETP Secretariat</h2>' +
      "<p>Whether you are an investor, an enterprise or a citizen with a question, we would like to hear from you.</p>" +
      '<form class="form" novalidate>' +
      '<div class="form__row"><label>Full name<input type="text" name="name" autocomplete="name" required /></label>' +
      '<label>Email<input type="email" name="email" autocomplete="email" required /></label></div>' +
      '<label>I am a<select name="type"><option>Investor</option><option>Business or SMME</option><option>Member of the public</option><option>Media</option><option>Development partner</option></select></label>' +
      '<label>Message<textarea name="message" rows="5" required></textarea></label>' +
      '<button type="submit" class="btn btn--navy">Send message</button>' +
      '<p class="form__status" role="status"></p></form></div>';
    document.body.appendChild(modal);
    form = modal.querySelector("form");
    status = modal.querySelector(".form__status");
    modal.addEventListener("mousedown", function (e) { if (e.target === modal) close(); });
    modal.querySelector(".cm__close").addEventListener("click", close);
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var ok = true;
      form.querySelectorAll("[required]").forEach(function (f) {
        var good = f.value.trim() !== "" && (f.type !== "email" || /\S+@\S+\.\S+/.test(f.value));
        f.classList.toggle("is-invalid", !good);
        if (!good) ok = false;
      });
      if (!ok) { status.textContent = "Please complete all fields with a valid email address."; status.className = "form__status err"; return; }
      // No server is connected, so the message is handed to the visitor's own email app.
      var d = Object.fromEntries(new FormData(form));
      var body = d.message.trim() + "\n\nFrom: " + d.name.trim() + " (" + d.type + ")\nReply to: " + d.email.trim();
      window.location.href = "mailto:betpsecretariat@gov.bw?subject=" + encodeURIComponent("Website enquiry from " + d.name.trim()) + "&body=" + encodeURIComponent(body);
      status.textContent = "Your email app should open with the message ready to send. If it does not, email betpsecretariat@gov.bw directly.";
      status.className = "form__status ok";
    });
    modal.addEventListener("keydown", function (e) {
      if (e.key !== "Tab") return;
      var f = modal.querySelectorAll("input, select, textarea, button");
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });
  }
  function open() {
    if (!modal) build();
    lastFocus = document.activeElement;
    modal.hidden = false;
    document.documentElement.classList.add("cm-open");
    modal.querySelector("input").focus();
  }
  function close() {
    if (!modal || modal.hidden) return;
    modal.hidden = true;
    document.documentElement.classList.remove("cm-open");
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  document.addEventListener("click", function (e) {
    if (e.target.closest("[data-open-contact]")) { e.preventDefault(); open(); }
  });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
})();
