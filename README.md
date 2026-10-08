# spoovio.com

The Spoovio website: plain HTML, CSS and a little JavaScript. No WordPress,
no database, no build step required to publish. Hosted on Codeberg Pages.

## What's where

    index.html              homepage
    portfolio/index.html    portfolio page
    404.html                "page not found"
    assets/css/style.css    all styles (colours and fonts are listed at the top)
    assets/js/site.js       filters, sticky Filters button, floating menu
    assets/fonts/           self-hosted fonts (SIL Open Font License)
    assets/covers/          project cover images
    tools/projects.json     the project list (both pages are built from it)
    tools/build.py          rebuilds the project lists in the two pages
    _redirects              www → spoovio.com, plus old WordPress addresses → new pages
    favicon.ico, favicon-32.png, apple-touch-icon.png, icon-192.png, icon-512.png   icons
    site.webmanifest        app/icon details for phones
    og-image.png            preview image when the site is shared on social media
    robots.txt, sitemap.xml search-engine files (sitemap dates update on each build)

## SEO

Each page has a title, description, canonical address, social-sharing tags and
schema.org structured data (Organization, WebSite, WebPage; on the portfolio a
CollectionPage, BreadcrumbList and the full project list). `tools/build.py`
regenerates the structured data and sitemap from `tools/projects.json`.

## Preview on your computer

    python3 -m http.server 8000
    # then open http://localhost:8000

## Add or change a project

1. Edit `tools/projects.json` (copy an existing entry; `kind` is one of
   design, web, video, podcast; `featured` 1–6 sets the homepage order).
2. Put its cover image in `assets/covers/` with the file name you used in `cover`.
3. Run `python3 tools/build.py`.
4. Commit and push to the `pages` branch. The site updates in a minute or two.

Any other text can be edited directly in the HTML files.
Only the parts between `<!-- build:… -->` markers are rewritten by the build.

## Fetch the old cover images (once, before the old hosting is cancelled)

    python3 tools/build.py --download-covers

Published on Codeberg Pages.
Live on spoovio.com