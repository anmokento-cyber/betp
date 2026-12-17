# BETP Website

A static, responsive website for the Botswana Economic Transformation Programme (BETP).
Plain HTML, CSS and JavaScript. No build step, no dependencies.

## Files

```
betp-website/
├── index.html      Page structure and content
├── css/styles.css  All styling (colours are set at the top under :root)
├── js/main.js      Home page: slider, menu, counters, sector filter, Year One gallery, form
├── js/page.js      Sector and project pages: menu, projects filter
├── sectors/        9 sector pages (generated)
├── projects/       26 project pages plus the all-projects directory (generated)
├── tools/build_pages.py   Generator for sectors/ and projects/ (see below)
├── images/
│   ├── gaborone-night.jpg   Hero background (slide 1)
│   ├── three-dikgosi.jpg    About section photo
│   ├── botswana-flag.jpg    Top bar flag
│   ├── sectors/             One photo per sector card (tourism, agriculture, manufacturing,
│   │                        financial-services, mining, infrastructure, healthcare,
│   │                        social-protection) plus energy.jpg (Projects section)
│   ├── photos/              Hero slides 2-3, news, engage and spare photos
│   └── year-one/            The 14 "BETP Year One" infographic slides (slide-01 to slide-14)
└── README.md
```

## Run it in VS Code

1. Unzip the folder and open it in VS Code (File > Open Folder).
2. Install the **Live Server** extension (by Ritwick Dey) from the Extensions panel.
3. Right-click `index.html` and choose **Open with Live Server**.
   The site opens in your browser and refreshes every time you save.

No extension? Just double-click `index.html` to open it in a browser.

## Sector and project pages

Every sector card on the home page opens its own page (`sectors/tourism.html`, etc.), which lists
its projects. Each project opens as its own page (`projects/xinii-resort.html`, etc.), and
`projects/index.html` lists all of them with a sector filter.

These pages are generated from the data at the top of `tools/build_pages.py`. To add or edit a
project, change its entry there (name, sector, location, stage, text, key facts, sources), then run:

    python3 tools/build_pages.py

Projects marked "Detailed project information will be published here as it is confirmed" only have
public names so far. Replace that text as details come in.

## Common edits

- **Colours:** change the variables at the top of `css/styles.css` (`--navy`, `--sky`, `--gold`).
- **Logo:** replace the `BETP` text block (`.brand__mark`) in `index.html` with
  `<img src="images/logo.svg" alt="BETP">`.
- **Hero photos:** each banner slide has its own photo, set in `.hero__photo`, `.hero__photo--2`
  and `.hero__photo--3` in the CSS.
- **Sector photos:** replace a file in `images/sectors/` with the same name. Education has a
  "Photo coming soon" placeholder: swap the `card__img--placeholder` div for
  `<div class="card__img"><img src="images/sectors/education.jpg" alt="..." /></div>`.
- **Year One slides:** replace a file in `images/year-one/` with the same name, or copy a
  `<figure class="yo-item">` block in the Year One section to add another. Clicking a slide
  opens it full size (arrow keys, swipe and Esc work).
- **News:** duplicate an `<article class="post">` block in the News section.
- **Contact form:** it only validates in the browser for now. Connect it to a form
  service (e.g. Formspree) or a backend before going live. See the TODO in `js/main.js`.

## Before going live

- Confirm the contact details (betpsecretariat@gov.bw and the Ministry of Finance phone line).
- Confirm all figures and sector names against the latest BETP publications.
- Add the official logo, and confirm you have the rights to use each photo.

## Resources pages (added)
- `faq.html`: 13 FAQs from the BETP FAQ document, tagged (About BETP, The Secretariat, Financing, Project owners) with filter chips and expand/collapse.
- `mid-year-review.html`: embedded PDF viewer plus download button. The PDF is `documents/BETP-Mid-Year-Review-2026.pdf`; replace the file to update it.
- `financier-form.html` + `js/financier-form.js`: 4-step Financier Information Form. **It has no backend yet**: set `ENDPOINT` at the top of `js/financier-form.js` to a secure server that accepts multipart form data. Until then it shows a "preview only, nothing was sent" message. It collects passport copies and financial statements, so review data-protection requirements before launch.
- Contact telephone is (+267) 395 0387; the Facebook page is linked in the top bar, contact section and footer.
- `python3 tools/build_pages.py` regenerates all of these along with the sector and project pages.

## Latest changes
- Sector "About" text now comes from the BETP website information document (`tools/sector_about.json`, loaded by `tools/build_pages.py`). Mining and Agriculture had no text in the document, so they keep short placeholder text.
- Energy and Mining are separate sectors (10 sectors in total). Water content from the document sits under Infrastructure, and the Glen Valley wastewater project moved there.
- Contact details use address, telephone and email icons.
- The Year One gallery auto-plays (pauses on hover, touch, when off-screen or when the pause button is pressed) and keeps the previous/next arrows.
- Header: About and Resources are dropdown menus; the search icon expands into an inline search box (press `/` or Ctrl+K).
- Year One is now a one-slide-at-a-time slideshow (autoplay, arrows, pause, dots, thumbnails; click a slide for full size).

## Site structure (restructure)
- Pages: `index.html` (lean Home), `about.html` (includes Our Journey), `year-one.html`, `engage.html`, `sectors/index.html`, plus sector, project, FAQ, Mid-Year Review and Financier form pages.
- The home sections live as editable pieces in `tools/partials/*.html`; `python3 tools/build_pages.py` assembles every page (including `index.html`) from them. Edit the partials or the script, not the generated HTML.
- Contact details are in the footer (`id="contact"`); the footer "Send a message" button opens a message window (`js/site.js`) that hands the message to the visitor's email app until a form backend is connected.
- **Tony** (`js/tony.js`) is a rule-based assistant that answers from the site's own content (`js/search-index.js`). It is not a generative AI. A real AI assistant would need a server holding an API key.
- Blue panels use the weave texture `images/texture-weave.svg` (set in `css/styles.css`).
