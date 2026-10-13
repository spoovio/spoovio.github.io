#!/usr/bin/env python3
"""Spoovio site builder.

Regenerates the project lists inside index.html and portfolio/index.html
from tools/projects.json. Only the parts between the
<!-- build:NAME --> ... <!-- /build:NAME --> markers are rewritten;
everything else in the HTML is yours to edit by hand.

Usage (from the repository root):
    python3 tools/build.py                    # rebuild the project lists
    python3 tools/build.py --download-covers  # also fetch missing cover images

Needs only Python 3 (no packages).
"""
import html
import json
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'tools' / 'projects.json'
COVERS = ROOT / 'assets' / 'covers'

KINDS = [  # id, filter label, group title, group description, lowercase tag
    ('design', 'Design', 'Graphic Design',
     'Graphic design & visual storytelling that turns reporting, data, and ideas into clear, compelling visuals.'),
    ('web', 'Web', 'Web Design & Development',
     'Web design and development for news platforms, interactive stories, and accessible digital experiences.'),
    ('video', 'Video', 'Video Production',
     'Podcast and video production that brings journalism to life across screens and sound.'),
    ('podcast', 'Podcast', 'Podcast Production',
     'Podcast and video production that brings journalism to life across screens and sound.'),
    ('interactive', 'Interactive', 'Interactive',
     'Web apps, charts and maps that let readers explore the data behind the story.'),
]
TABLE_KINDS = {'interactive'}  # shown as a table on the portfolio page, never as tiles
HOME_SLOTS = ['c6 r4', 'c3 r4', 'c3 r4', 'c4 r3', 'c4 r3', 'c4 r3']
ICON = ('<svg class="ph" width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.4" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="1.5"></rect>'
        '<circle cx="9" cy="10" r="1.8"></circle><path d="M21 16l-5-5-9 9"></path></svg>')

e = lambda s: html.escape(s, quote=True)


def domain(url):
    host = urlparse(url).netloc
    return host[4:] if host.startswith('www.') else host


SIZES_TILE = '(max-width: 599px) 82vw, (max-width: 1199px) 46vw, 384px'
SIZES_BIG = '(max-width: 599px) 82vw, (max-width: 1199px) 46vw, 576px'
SIZES_PORTFOLIO = '(max-width: 1199px) calc(100vw - 32px), 288px'


COVER_WIDTHS = (400, 640, 1280)


def variants(cover):
    """Optimised copies next to the original: name-400.webp, name-640.webp and name-1280.webp."""
    stem = cover.rsplit('.', 1)[0]
    files = [f'{stem}-{w}.webp' for w in COVER_WIDTHS]
    return files if all((COVERS / f).exists() for f in files) else None


def cover_img(p, prefix, load, prio, sizes):
    if not p.get('cover'):
        return ''
    base = f'{prefix}assets/covers/'
    v = variants(p['cover'])
    if not v:  # no optimised copies yet: use the original file
        return f'<img src="{base}{e(p["cover"])}" alt="" loading="{load}" decoding="async"{prio}>'
    srcset = ', '.join(f'{base}{e(f)} {w}w' for f, w in zip(v, COVER_WIDTHS))
    return (f'<img src="{base}{e(v[1])}" srcset="{srcset}" '
            f'sizes="{sizes}" width="1280" height="720" alt="" loading="{load}" decoding="async"{prio}>')


def tile(p, cls, prefix, show_kind, attrs='', eager=False, priority=False, sizes=SIZES_TILE):
    client = p.get('client') or domain(p['url'])
    kind = f'<span class="kind">{p["kind"]}</span> · ' if show_kind else ''
    load = 'eager' if eager else 'lazy'
    prio = ' fetchpriority="high"' if priority else ''
    img = cover_img(p, prefix, load, prio, sizes)
    return (f'<a class="{cls}" href="{e(p["url"])}" target="_blank" rel="noopener"{attrs}>\n'
            f'<div class="cover">{ICON}{img}</div>\n'
            f'<div class="cap"><span class="ext" aria-hidden="true">↗</span>'
            f'<h3 class="tt clamp">{e(p["title"])}</h3>'
            f'<div class="meta">{kind}{e(client)}</div>'
            f'<span class="sr">(opens {e(domain(p["url"]))} in a new tab)</span></div>\n</a>')


def counts(projects):
    c = {'all': len(projects)}
    for k, *_ in KINDS:
        c[k] = sum(1 for p in projects if p['kind'] == k)
    return c


def active_kinds(c):
    return [(k, l) for k, l, *_ in KINDS if c.get(k)]


def filter_buttons(c, skip=()):
    out = []
    kinds = [k for k in active_kinds(c) if k[0] not in skip]
    for fid, label in [('all', 'All')] + kinds:
        on = 'true' if fid == 'all' else 'false'
        out.append(f'<button type="button" class="fb c2 r1 m2" data-filter="{fid}" data-label="{label}" '
                   f'data-count="{c[fid]}" aria-pressed="{on}">{label} <span class="cnt">{c[fid]}</span></button>')
    out += ['<div class="sp c2 r1"></div>'] * (4 - len(kinds))  # keep the row 12 columns wide
    return '\n'.join(out)


def dock_options(c, skip=()):
    out = []
    for fid, label in [('all', 'All')] + [k for k in active_kinds(c) if k[0] not in skip]:
        on = 'true' if fid == 'all' else 'false'
        out.append(f'<button type="button" class="fopt" data-filter="{fid}" aria-pressed="{on}">'
                   f'<span>{label}</span><span class="cnt">{c[fid]}</span></button>')
    return '\n'.join(out)


def home_tiles(projects):
    projects = [p for p in projects if p['kind'] not in TABLE_KINDS]  # no thumbnails, so not on the homepage
    featured = sorted([p for p in projects if p.get('featured')], key=lambda p: p['featured'])[:6]
    out = []
    for i, p in enumerate(featured):
        cls = 'tile ' + HOME_SLOTS[i] + (' big' if i == 0 else '')
        out.append(tile(p, cls, '', True, f' data-kind="{p["kind"]}" data-featured="{i + 1}"',
                        sizes=SIZES_BIG if i == 0 else SIZES_TILE))
    for p in projects:  # the rest stay hidden until a filter asks for them
        if p in featured:
            continue
        out.append(tile(p, 'tile', '', True, f' data-kind="{p["kind"]}" hidden'))
    return '\n'.join(out)


def portfolio_groups(projects):
    out, first_group = [], True
    for k, _label, title, desc in KINDS:
        items = [p for p in projects if p['kind'] == k]
        if not items:
            continue
        out.append(f'<div class="grp" data-kind="{k}">\n<div class="sp full r1"></div>\n'
                   f'<h2 class="b gs r1 gh"><span class="sq" aria-hidden="true"></span><span>{e(title)}</span>'
                   f'<span class="gc">{len(items)}</span></h2>\n<p class="b c9 r1 gd">{e(desc)}</p>')
        if k in TABLE_KINDS:
            out.append(project_table(items, title, k))
        else:
            out.extend(tile(p, 'tile c3 r3', '../', False, sizes=SIZES_PORTFOLIO) for p in items)
        out.append('</div>')
        first_group = False
    return '\n'.join(out)

PER_PAGE = 10  # rows per page in project tables
CURRENT = ' aria-current="page"'


def project_table(items, title, kind, hidden=False):
    # rows are 48px (half a grid square), so the table always ends on a grid line
    pages = -(-len(items) // PER_PAGE)
    span_all = -(-(len(items) + 1) // 2)                      # every row visible (no JavaScript)
    span = -(-(min(len(items), PER_PAGE) + 2) // 2) if pages > 1 else span_all  # header + 10 rows + page buttons
    rows = []
    for i, p in enumerate(items):
        pg = i // PER_PAGE + 1
        partner = p.get('client') or domain(p['url'])
        cls = ' class="off"' if pg > 1 else ''
        rows.append(f'<tr data-pg="{pg}"{cls}><th scope="row"><span class="cl2">{e(p["title"])}</span></th><td><span class="cl2">{e(partner)}</span></td>'
                    f'<td><span class="kind">{e(p.get("subcategory", ""))}</span></td>'
                    f'<td class="tlink"><a href="{e(p["url"])}" target="_blank" rel="noopener">open<span aria-hidden="true"> ↗</span>'
                    f'<span class="sr"> {e(p["title"])} (opens {e(domain(p["url"]))} in a new tab)</span></a></td></tr>')
    pager = ''
    if pages > 1:
        nums = ''.join(f'<button type="button" class="pgb pgn" data-go="{n}" aria-label="Page {n}"'
                       f'{CURRENT if n == 1 else ""}>{n}</button>' for n in range(1, pages + 1))
        pager = (f'<nav class="pager" aria-label="{e(title)} pages">'
                 f'<span class="pgi" aria-live="polite">1–{min(len(items), PER_PAGE)} of {len(items)}</span>'
                 f'<button type="button" class="pgb" data-go="prev" aria-label="Previous page" disabled>←</button>{nums}'
                 f'<button type="button" class="pgb" data-go="next" aria-label="Next page">→</button></nav>\n')
    hide = ' hidden' if hidden else ''
    return (f'<div class="ptbl full" data-kind="{kind}"{hide} data-pages="{pages}" data-per="{PER_PAGE}" data-total="{len(items)}" '
            f'style="--span: {span}; --span-all: {span_all}">\n<table>\n'
            f'<caption class="sr">{e(title)} projects</caption>\n'
            '<colgroup><col class="w8"><col class="w2"><col class="w1"><col class="w1"></colgroup>\n'
            '<thead><tr><th scope="col">Project</th><th scope="col">Media partner</th>'
            '<th scope="col">Type</th><th scope="col"><span class="sr">Link</span></th></tr></thead>\n'
            '<tbody>\n' + '\n'.join(rows) + '\n</tbody>\n</table>\n' + pager + '</div>')


def home_tables(projects):
    # on the homepage a table only appears when its filter is chosen
    out = []
    for k, _label, title, _desc in KINDS:
        items = [p for p in projects if p['kind'] == k]
        if k in TABLE_KINDS and items:
            out.append(project_table(items, title, k, hidden=True))
    return '\n'.join(out)


SITE = 'https://spoovio.com/'
ORG_ID = SITE + '#organization'
SITE_ID = SITE + '#website'
ORG_DESC = ('Spoovio is a collective of digital creatives and geeks united by a shared passion: our love for journalism. '
            'We design and produce multimedia journalism—graphics, websites, video, and podcasts—while helping newsrooms '
            'engage audiences, build memberships, and streamline workflows with custom tools.')
SERVICES = [
    ('Multimedia Production', 'Graphic design & visual storytelling, web design and development, podcast and video production.'),
    ('Audience Engagement', 'Subscription and membership model design, engagement strategies, tools, funnels, and insights.'),
    ('Web Apps & Micro SaaS', 'Custom web apps to visualise datasets, maps, and editorial insights; internal newsroom tools; automation and dashboards.'),
]
TEAM = [('Christos Tsamardas', 'Web Developer'), ('Elli Xypolitaki', 'Podcast Producer'),
        ('Fanis Kollias', 'Founder & Creative Producer'), ('Joanna Poupaki', 'Multimedia Designer')]
SAME_AS = ['https://www.instagram.com/spoovioproductions/', 'https://www.linkedin.com/company/spoovio', 'https://twitter.com/spoovio']
GENRE = {'design': 'Graphic design', 'web': 'Web design and development', 'video': 'Video production',
         'podcast': 'Podcast production', 'interactive': 'Interactive journalism'}


def organization(full=True):
    org = {'@type': 'Organization', '@id': ORG_ID, 'name': 'Spoovio', 'url': SITE,
           'logo': {'@type': 'ImageObject', 'url': SITE + 'icon-512.png', 'width': 512, 'height': 512}}
    if not full:
        return org
    org.update({
        'image': SITE + 'og-image.png',
        'description': ORG_DESC,
        'slogan': 'Your partner in journalism',
        'email': 'hello@spoovio.com',
        'contactPoint': {'@type': 'ContactPoint', 'contactType': 'customer support', 'email': 'hello@spoovio.com'},
        'sameAs': SAME_AS,
        'knowsAbout': ['Journalism', 'Graphic design', 'Visual storytelling', 'Data visualisation', 'Web design',
                       'Web development', 'Podcast production', 'Video production', 'Audience engagement',
                       'Membership models', 'Newsroom tools'],
        'founder': {'@type': 'Person', 'name': 'Fanis Kollias', 'jobTitle': 'Founder & Creative Producer'},
        'member': [{'@type': 'OrganizationRole', 'roleName': role,
                    'member': {'@type': 'Person', 'name': name, 'jobTitle': role}} for name, role in TEAM],
        'makesOffer': [{'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': n, 'description': d,
                                                          'provider': {'@id': ORG_ID}}} for n, d in SERVICES],
    })
    return org


def website():
    return {'@type': 'WebSite', '@id': SITE_ID, 'url': SITE, 'name': 'Spoovio', 'inLanguage': 'en',
            'publisher': {'@id': ORG_ID}}


def ld(graph):
    data = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=1)
    return '<script type="application/ld+json">\n' + data.replace('</', '<\\/') + '\n</script>'


def meta_of(page_text, name):
    m = re.search(rf'<meta name="{name}" content="([^"]*)"', page_text)
    return html.unescape(m.group(1)) if m else ''


def home_schema(page_text):
    title = re.search(r'<title>(.*?)</title>', page_text).group(1)
    return ld([organization(), website(),
               {'@type': 'WebPage', '@id': SITE + '#webpage', 'url': SITE, 'name': html.unescape(title),
                'description': meta_of(page_text, 'description'), 'inLanguage': 'en',
                'isPartOf': {'@id': SITE_ID}, 'about': {'@id': ORG_ID},
                'primaryImageOfPage': {'@type': 'ImageObject', 'url': SITE + 'og-image.png'}}])


def portfolio_schema(page_text, projects):
    url = SITE + 'portfolio/'
    title = re.search(r'<title>(.*?)</title>', page_text).group(1)
    items = []
    for i, p in enumerate(projects, 1):
        work = {'@type': 'CreativeWork', 'name': p['title'], 'url': p['url'], 'genre': GENRE[p['kind']],
                'creator': {'@id': ORG_ID}}
        if p.get('client'):
            work['publisher'] = {'@type': 'Organization', 'name': p['client']}
        if p.get('cover') and (COVERS / p['cover']).exists():
            v = variants(p['cover'])
            work['image'] = SITE + 'assets/covers/' + (v[-1] if v else p['cover'])
        items.append({'@type': 'ListItem', 'position': i, 'item': work})
    return ld([organization(full=False), website(),
               {'@type': 'CollectionPage', '@id': url + '#webpage', 'url': url, 'name': html.unescape(title),
                'description': meta_of(page_text, 'description'), 'inLanguage': 'en',
                'isPartOf': {'@id': SITE_ID}, 'about': {'@id': ORG_ID},
                'breadcrumb': {'@id': url + '#breadcrumb'}, 'mainEntity': {'@id': url + '#projects'}},
               {'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': [
                   {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE},
                   {'@type': 'ListItem', 'position': 2, 'name': 'Portfolio', 'item': url}]},
               {'@type': 'ItemList', '@id': url + '#projects', 'name': 'Spoovio portfolio',
                'numberOfItems': len(items), 'itemListElement': items}])


def write_sitemap():
    today = date.today().isoformat()
    urls = [(SITE, '1.0'), (SITE + 'portfolio/', '0.8')]
    body = ''.join(f'  <url>\n    <loc>{u}</loc>\n    <lastmod>{today}</lastmod>\n    <priority>{pr}</priority>\n  </url>\n'
                   for u, pr in urls)
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
                                      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + '</urlset>\n',
                                      encoding='utf-8')


def inline_css():
    """assets/css/style.css is the source; it is copied into each page so the first paint needs no extra request."""
    css = (ROOT / 'assets' / 'css' / 'style.css').read_text(encoding='utf-8')
    css = css.replace('url(../fonts/', 'url(/assets/fonts/')
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)          # drop comments
    css = re.sub(r'\s*\n\s*', '\n', css).strip()
    return '<style>\n' + css + '\n</style>'


def minify_js():
    """assets/js/site.js is the source; pages load the smaller assets/js/site.min.js."""
    src = (ROOT / 'assets' / 'js' / 'site.js').read_text(encoding='utf-8')
    src = re.sub(r'/\*.*?\*/', '', src, flags=re.S)                 # block comments
    lines = [ln.strip() for ln in src.splitlines()]
    lines = [ln for ln in lines if ln and not ln.startswith('//')]    # blank lines, line comments
    (ROOT / 'assets' / 'js' / 'site.min.js').write_text('\n'.join(lines) + '\n', encoding='utf-8')


def fill(text, name, body):
    pat = re.compile(rf'(<!-- build:{name} -->)(.*?)(<!-- /build:{name} -->)', re.S)
    if not pat.search(text):
        sys.exit(f'marker build:{name} not found')
    return pat.sub(lambda m: m.group(1) + '\n' + body + '\n' + m.group(3), text)


def download_covers(projects):
    COVERS.mkdir(parents=True, exist_ok=True)
    for p in projects:
        dest = COVERS / p.get('cover', '')
        if not p.get('cover') or not p.get('cover_source') or dest.exists():
            continue
        try:
            req = urllib.request.Request(p['cover_source'], headers={'User-Agent': 'spoovio-build'})
            with urllib.request.urlopen(req, timeout=30) as r:
                dest.write_bytes(r.read())
            print('  got', dest.name)
        except Exception as err:  # keep going; a missing cover shows the placeholder
            print('  could not fetch', p['cover_source'], '-', err)


def main():
    projects = [p for p in json.loads(DATA.read_text(encoding='utf-8'))['projects'] if not p.get('hidden')]
    for p in projects:
        assert p['kind'] in {k for k, *_ in KINDS}, f'unknown kind: {p["kind"]}'
    if '--download-covers' in sys.argv:
        print('Downloading missing covers into assets/covers/ ...')
        download_covers(projects)
    c = counts(projects)

    home = ROOT / 'index.html'
    t = home.read_text(encoding='utf-8')
    t = fill(t, 'filters', filter_buttons(c))
    t = fill(t, 'projects', home_tiles(projects))
    t = fill(t, 'table', home_tables(projects))
    t = fill(t, 'dock', dock_options(c))
    t = re.sub(r'(data-total>)\d+(<)', rf'\g<1>{c["all"]}\2', t)
    t = fill(t, 'css', inline_css())
    t = fill(t, 'schema', home_schema(t))
    home.write_text(t, encoding='utf-8')

    port = ROOT / 'portfolio' / 'index.html'
    t = port.read_text(encoding='utf-8')
    t = fill(t, 'filters', filter_buttons(c))
    t = fill(t, 'groups', portfolio_groups(projects))
    t = fill(t, 'dock', dock_options(c))
    t = fill(t, 'css', inline_css())
    t = fill(t, 'schema', portfolio_schema(t, projects))
    port.write_text(t, encoding='utf-8')
    write_sitemap()
    minify_js()
    print(f'Built {c["all"]} projects:', ', '.join(f'{k} {c[k]}' for k, *_ in KINDS if c[k]))


if __name__ == '__main__':
    main()
