# spoovio.com

The Spoovio website, built with plain HTML, CSS and a little JavaScript.
There's no WordPress and no database. It is hosted for free on GitHub Pages.

- Live site: https://spoovio.com
- Repository: https://github.com/spoovio/spoovio.github.io (branch `pages`)

Anything saved to the `pages` branch goes live within a minute or two.

---

## What's where

    index.html              homepage
    portfolio/index.html    portfolio page
    404.html                "page not found"
    assets/css/style.css    all styles (colours and fonts are listed at the top)
    assets/js/site.js       filters, sticky Filters button, floating menu, dropdowns, table pages
    assets/js/site.min.js   the smaller copy the pages actually load (made by the build tool)
    assets/fonts/           self-hosted fonts (SIL Open Font License)
    assets/covers/          project cover images, plus small, medium and large WebP copies of each
    assets/partners/        partner logos for "Our partners"
    tools/projects.json     the list of projects (both pages are built from it)
    tools/build.py          rebuilds the project lists, styles, structured data and sitemap
    originals/, coming-soon/, contact/, feed/   small pages that send old WordPress addresses to the new ones
    wp-sitemap.xml, page-sitemap.xml, sitemap_index.xml   old WordPress sitemap addresses, pointing to sitemap.xml
    CNAME                   tells GitHub Pages the site's domain (spoovio.com)
    .nojekyll               tells GitHub Pages to publish the files exactly as they are
    favicon.ico, favicon-32.png, apple-touch-icon.png, icon-192.png, icon-512.png   icons
    site.webmanifest        app/icon details for phones
    og-image.png            preview image shown when the site is shared on social media
    robots.txt, sitemap.xml files for search engines

## Design

| | |
|---|---|
| Background | `#0B0B0B` |
| Grid lines | `#262626` |
| Cells | `#101010` |
| Text | `#E8E8E8` |
| Green | `#4BF58E` |
| Muted text | `#8A8A8A` |
| Headings, menus, labels | Spline Sans Mono |
| Body text | Atkinson Hyperlegible |

The layout sits on a 96 px graph-paper grid of 12 columns on desktop.
Below 1200 px wide it switches to 4 columns, and the homepage projects become a swipeable slider.

---

## Editing on GitHub (no software needed)

1. Open the file on github.com and click the pencil icon (**Edit**).
2. Make the change and click **Commit changes** at the bottom. The site updates in a minute or two.
3. To replace a file, open its folder, click **Add file → Upload file** and drop a file with the same name.
   Make sure the branch picker shows `pages` first.

### Text (copy)

Edit `index.html` for the homepage and `portfolio/index.html` for the portfolio page.
You can change text anywhere **except** between `<!-- build:… -->` and `<!-- /build:… -->` markers.
The build tool rewrites those parts, so changes there would be lost.

Some things appear on both pages, so change them in both files:

- the top menu
- the full-screen menu (the one opened by the green square button)
- the contact block

### Products menu

"products" is a dropdown in two places on each page:

- the top bar: search for `id="products-menu"`
- the full-screen menu: search for `id="menu-products"`

Each dropdown holds one line per product:

| Place | Product link | "More products soon" |
|---|---|---|
| Top bar | `<a class="ddi" …>` | `<span class="ddi soon" …>` |
| Full-screen menu | `<a class="msub" …>` | `<span class="msub soon" …>` |

To add a product:

1. Copy the `Ledepost_` line in both places and change the name and address.
2. Keep `target="_blank" rel="noopener"` so the link opens in a new tab.

When you no longer need "More products soon", delete its line in both places.

The full-screen menu items are numbered (`<span class="n">03</span>`).
Products inside the dropdown have no numbers, so renumber only if you add or remove a main item.

### Partners

Partner logos live in `assets/partners/`, and the "Our partners" list is in `index.html`
(search for `plink`). To add a partner:

1. Upload the logo.
2. Copy an existing partner block and change the name, website address and logo file name.

Logos are shown in white automatically, so any colour logo with a transparent background works.
If a logo file is missing, the partner's name is shown instead.

### Styles

The styles are copied **into** each page so they load faster.
This means `assets/css/style.css` is only the master copy: editing it on its own changes nothing on the live site.

- **Small tweak without the build tool:** edit the same rule inside the `<style>` block in both
  `index.html` and `portfolio/index.html`. Do the same in `style.css` so the master copy stays in step.
- **With the build tool:** edit `style.css`, run `python3 tools/build.py`, and upload both
  `index.html` files.

### JavaScript

The pages load `assets/js/site.min.js`, a smaller copy of `assets/js/site.js` made by the build tool.
If you edit `site.js`, run the build (or ask Claude) so `site.min.js` is updated too.

### External links

All links to other websites open in a new tab.
Give every new external link `target="_blank" rel="noopener"`.

---

## Adding or changing a project

Projects are listed in `tools/projects.json`. Each one looks like this:

    {
      "kind": "design",
      "title": "Rearming Europe",
      "client": "Investigate Europe and Reporters United",
      "url": "https://www.investigate-europe.eu/themes/investigations/rearming-europe",
      "cover": "Rearm-cover.jpg",
      "featured": 1
    }

| Field | What it does |
|---|---|
| `kind` | One of `design`, `web`, `video`, `podcast`, `interactive`. Filters only appear for kinds that have visible projects. |
| `title`, `client` | The text shown under the image. |
| `url` | Where the tile links to (opens in a new tab). |
| `cover` | The image file name in `assets/covers/`. Use a landscape image about 1200 px wide, JPG or WebP, under 300 KB. |
| `subcategory` | Only for `interactive` projects: shown in the Type column, e.g. `web app` or `chart`. |
| `featured` | Optional, `1` to `6`. Sets the six projects on the homepage and their order. Only one project per number. |
| `hidden` | Optional, `true`. Keeps a project in the list but off the site. The video projects are hidden this way for now. |

### Interactive projects

Interactive projects have no thumbnail. They appear as a table with four columns:
Project, Media partner, Type and a link that opens in a new tab.

- **Portfolio page:** the table is always shown, in its own section.
- **Homepage:** the table appears in place of the thumbnails when someone picks the Interactive filter.

`featured` doesn't apply to interactive projects. An example entry:

    {
      "kind": "interactive",
      "title": "Greek parliament voting tracker",
      "client": "Vouliwatch",
      "subcategory": "web app",
      "url": "https://example.com/"
    }

`client` fills the Media partner column. If it's empty, the website's address is shown instead.

The table shows 10 projects per page, with page buttons underneath. To change the number,
edit `PER_PAGE = 10` near the top of `tools/build.py` and rebuild.

Projects appear in the order they're listed, so put new ones at the top.
Then:

1. Edit `tools/projects.json` on GitHub and upload the cover image to `assets/covers/`.
2. Rebuild the pages. You can do this in either of two ways:
   - **On your computer:** install Python from python.org once, download the repository, and run
     `python3 tools/build.py` (on Windows: `py tools\build.py`). Then upload the new `index.html`,
     `portfolio/index.html` and `sitemap.xml`.
   - **With Claude:** share the updated `projects.json` and ask for the rebuilt files.

### Cover images

To keep the site fast, every cover has three optimised WebP copies next to the original:

    Rearm-cover.jpg          the original (used only as a fallback)
    Rearm-cover-400.webp     400 px wide
    Rearm-cover-640.webp     640 px wide
    Rearm-cover-1280.webp    1280 px wide

Visitors' browsers pick the smallest copy that looks sharp on their screen.
If the three copies of a cover are missing, the site uses the original instead. It still works, just more slowly.

To make the copies for a new cover, you can:

- **Ask Claude:** send the image and ask for the three WebP copies.
- **Make them yourself:** use [squoosh.app](https://squoosh.app) in your browser. Export the image three times
  as WebP (quality about 75), resized to 400, 640 and 1280 px wide, named as above.

Until you rebuild, the new project won't show on the site.
The build updates the tiles, filter counts, Filters button, the "View all … projects" number,
the structured data for Google and the sitemap dates.

---

## SEO

Each page has:

- a title, a description and a canonical address
- social-sharing tags (Open Graph and Twitter), using `og-image.png`
- schema.org structured data: Organization, WebSite and WebPage. The portfolio page adds CollectionPage, BreadcrumbList and the full project list.

Old WordPress addresses redirect to the new pages through the small redirect pages listed above.
`www.spoovio.com` redirects to `spoovio.com` automatically (GitHub Pages does this).
`sitemap.xml` is submitted in Google Search Console.
After big changes, use **URL inspection → Request indexing** there.

---

## Hosting and domain

### GitHub Pages

- The repository must stay **public** (free GitHub accounts only publish public repositories).
- The site is served from the `pages` branch (Settings → Pages → Deploy from a branch → `pages`, `/ (root)`).
- The custom domain is set in Settings → Pages and stored in the `CNAME` file. Don't delete that file.
- The HTTPS certificate is created and renewed by GitHub automatically (Settings → Pages → Enforce HTTPS).
- `spoovio.com` is verified in the account's Settings → Pages, which stops anyone else claiming the domain on GitHub.

### DNS

DNS is managed at **Papaki**, in the hosting plan's DNS zone editor (Plesk). The website records are:

| Name | Type | Value |
|---|---|---|
| `spoovio.com` | A | `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153` |
| `spoovio.com` | AAAA | `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153` |
| `www` | CNAME | `spoovio.github.io.` |
| `viz` | CNAME | `spoovio.github.io.` (the viz repository) |
| `_github-pages-challenge-spoovio` | TXT | GitHub domain verification |

### Email

Email is on **Proton** and was not affected by the move. Never change or delete:

- the MX records
- the `protonmail-verification` TXT record
- the SPF TXT record
- the `protonmail._domainkey` CNAME records (DKIM)
- the `_dmarc` TXT record, if there is one

### Before cancelling the Papaki hosting plan

The DNS zone lives inside the hosting plan, so cancelling it deletes every record, email included.

1. Move DNS first, to Papaki's free DNS service or to Cloudflare.
2. Recreate **every** record there, including Proton, Brevo, Google, `_atproto`, any subdomains and the GitHub records above.
3. Check that email and the site still work.
4. Only then cancel the hosting. Keep the domain registration itself.

---

## Preview on your computer (optional)

    python3 -m http.server 8000
    # then open http://localhost:8000
