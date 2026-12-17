# BETP Website

A static, responsive website for the Botswana Economic Transformation Programme (BETP).
Plain HTML, CSS and JavaScript. No build step, no dependencies.

## Files

```
betp-website/
├── index.html      Page structure and content
├── css/styles.css  All styling (colours are set at the top under :root)
├── js/main.js      Slider, mobile menu, counters, sector filter, form
└── README.md
```

## Run it in VS Code

1. Unzip the folder and open it in VS Code (File > Open Folder).
2. Install the **Live Server** extension (by Ritwick Dey) from the Extensions panel.
3. Right-click `index.html` and choose **Open with Live Server**.
   The site opens in your browser and refreshes every time you save.

No extension? Just double-click `index.html` to open it in a browser.

## Common edits

- **Colours:** change the variables at the top of `css/styles.css` (`--navy`, `--sky`, `--gold`).
- **Logo:** replace the `BETP` text block (`.brand__mark`) in `index.html` with
  `<img src="images/logo.svg" alt="BETP">`.
- **Hero images:** add a `background-image` to `.hero` in the CSS.
- **News:** duplicate an `<article class="post">` block in the News section.
- **Contact form:** it only validates in the browser for now. Connect it to a form
  service (e.g. Formspree) or a backend before going live. See the TODO in `js/main.js`.

## Before going live

- Confirm the contact details (currently Ministry of Finance public relations).
- Confirm all figures and sector names against the latest BETP publications.
- Add official logos and photography with the right permissions.
