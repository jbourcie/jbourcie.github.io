"""Deterministic, dependency-free rendering of the eight checked-in static pages."""
import argparse
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

try:
    from .refresh_bibliography import render, title_key, doi
except ImportError:
    from refresh_bibliography import render, title_key, doi

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = "https://jbourcie.github.io/"


def load(name):
    return json.loads((ROOT / "data" / name).read_text())


def esc(value):
    return html.escape(str(value), quote=True)


def slugify(title):
    text = unicodedata.normalize("NFKD", html.unescape(title)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def doctoral(records, current):
    articles = []
    for r in records:
        period = r["start"] + " – present" if current else r["period"]
        if r.get("partner"):
            period += " · " + r["partner"]
        topic = '<h4>' + esc(r["topic"]) + '</h4>' if current else '<p>' + esc(r["topic"]) + '</p>'
        description = '<p>' + esc(r["description"]) + '</p>' if r.get("description") else ''
        articles.append('<article><h3>' + esc(r["name"]) + '</h3><p class="meta">' + esc(period) + '</p>' + topic + description + '<p class="meta">Co-supervision: ' + esc(r["supervision"]) + '</p></article>')
    return '<div class="entries">' + '\n'.join(articles) + '</div>'


def render_site(bibliography=None):
    pages = load("pages.json")
    selected = load("selected-publications.json")
    bibliography = load("bibliography.json") if bibliography is None else bibliography
    # Keep one occurrence per work on the publications page.
    selected_titles = {title_key(r["title"]) for r in selected}
    selected_dois = {doi(r.get("doi")) for r in selected if r.get("doi")}
    further = [r for r in bibliography if title_key(r["title"]) not in selected_titles and (not r.get("doi") or doi(r["doi"]) not in selected_dois)]
    phd = load("doctoral-research.json")
    base = (ROOT / 'templates/base.html').read_text()
    logos = []
    for name, file, url, width, height in [
        ('UPPA — Université de Pau et des Pays de l’Adour', 'uppa.png', 'https://www.univ-pau.fr/', 478, 122),
        ('LIUPPA — Laboratoire d’Informatique de l’UPPA', 'liuppa.jpg', 'https://liuppa.univ-pau.fr/', 387, 85),
        ('ISA — Institut Supérieur Aquitain', 'isa.png', 'https://isa.univ-pau.fr/', 1575, 1575),
        ('ISA NUM — Formation ingénieur en informatique', 'isa-num.png', 'https://isanum.univ-pau.fr/', 425, 225),
    ]:
        logos.append(f'<a href="{url}"><img src="/assets/images/{file}" alt="{esc(name)}" width="{width}" height="{height}" loading="lazy"></a>')
    outputs = {}
    for p in pages:
        content = (ROOT / 'templates/pages' / ((p['slug'] or 'home') + '.html')).read_text()
        slots = {'HOME_PUBLICATIONS': render([selected[i] for i in [0, 1, 2, 3, 6, 8]], compact=True), 'SELECTED_PUBLICATIONS': render(selected), 'BIBLIOGRAPHY': render(further), 'CURRENT_PHD': doctoral(phd['current'], True), 'COMPLETED_PHD': doctoral(phd['completed'], False), 'PREVIOUS_PHD': ''.join('<p>' + esc(r['name']) + ' — ' + esc(r['description']) + '</p>' for r in phd['previous'])}
        for key, value in slots.items():
            content = content.replace('{{' + key + '}}', value)
        headings = []
        def heading(match):
            title = match[1]
            anchor = slugify(title)
            headings.append((anchor, title))
            return f'<h2 id="{anchor}">{title}</h2>'
        content = re.sub(r'<h2>(.*?)</h2>', heading, content)
        if p['slug']:
            toc = '<nav class="page-nav" aria-label="On this page"><span>On this page</span>' + ''.join(f'<a href="#{anchor}">{title}</a>' for anchor, title in headings) + '</nav>'
            content = re.sub(r'(</h1>)', r'\1' + toc, content, count=1)
            content = content.replace('<div class="eyebrow">Academic profile</div>', '<a class="breadcrumb" href="/">Home</a><span class="eyebrow">Academic profile</span>')
        nav = ''.join('<a href="/' + (item['slug'] + '/' if item['slug'] else '') + '"' + (' aria-current="page"' if item['slug'] == p['slug'] else '') + '>' + esc(item['label']) + '</a>' for item in pages)
        values = {'TITLE': esc(p['title']), 'DESCRIPTION': esc(p['description']), 'URL': CANONICAL + (p['slug'] + '/' if p['slug'] else ''), 'NAVIGATION': nav, 'CONTENT': content, 'LOGOS': ''.join(logos), 'STRUCTURED_DATA': '<script type="application/ld+json">' + json.dumps(load('profile.json'), ensure_ascii=False).replace('<', '\\u003c') + '</script>' if not p['slug'] else ''}
        result = base
        for key, value in values.items():
            result = result.replace('{{' + key + '}}', value)
        if re.search(r'{{[A-Z_]+}}', result):
            raise ValueError('Unresolved template slot')
        outputs[ROOT / p['slug'] / 'index.html'] = result
    urls = [CANONICAL + (p['slug'] + '/' if p['slug'] else '') for p in pages]
    outputs[ROOT / 'sitemap.xml'] = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join('  <url><loc>' + url + '</loc></url>\n' for url in urls) + '</urlset>\n'
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Fail if generated files are stale')
    args = parser.parse_args()
    outputs = render_site()  # Validate every input before writing anything.
    stale = [p for p, text in outputs.items() if not p.exists() or p.read_text() != text]
    if args.check:
        if stale:
            print('Regenerate with python3 scripts/build_site.py: ' + ', '.join(str(p.relative_to(ROOT)) for p in stale), file=sys.stderr)
            return 1
    else:
        for p in stale:
            p.write_text(outputs[p])
    return 0


if __name__ == '__main__':
    sys.exit(main())
