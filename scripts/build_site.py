"""Deterministic, dependency-free rendering of bilingual static pages."""
import argparse
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

try:
    from .refresh_bibliography import render, title_key, doi, citation_id, bibtex
    from .localization import translate, translations, localize_html
except ImportError:
    from refresh_bibliography import render, title_key, doi, citation_id, bibtex
    from localization import translate, translations, localize_html

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = 'https://jbourcie.github.io/'
LANGUAGES = ('en', 'fr')


def load(name):
    return json.loads((ROOT / 'data' / name).read_text())


def esc(value):
    return html.escape(str(value), quote=True)


def route(slug='', lang='en'):
    return '/' + ('fr/' if lang == 'fr' else '') + (slug + '/' if slug else '')


def slugify(title):
    text = unicodedata.normalize('NFKD', html.unescape(title)).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


def doctoral(records, current, lang, tr, ui):
    articles = []
    for r in records:
        period = tr(r['start']) + ' – ' + ui['present'] if current else r['period']
        if r.get('partner'):
            period += ' · ' + tr(r['partner'])
        topic = '<h4>' + esc(tr(r['topic'])) + '</h4>' if current else '<p>' + esc(tr(r['topic'])) + '</p>'
        description = '<p>' + esc(tr(r['description'])) + '</p>' if r.get('description') else ''
        articles.append('<article id="' + slugify(r['name']) + '"><h3>' + esc(r['name']) + '</h3><p class="meta">' + esc(period) + '</p>' + topic + description + '<p class="meta">' + ui['cosupervision'] + ': ' + esc(r['supervision']) + '</p></article>')
    return '<div class="entries">' + '\n'.join(articles) + '</div>'


def projects(data, lang, ui):
    p = data['featured']
    featured = '<article class="featured-project" id="edt"><p class="eyebrow">' + ui['main_project'] + ' · ' + p['period'] + '</p><h3>' + esc(p['name']) + '</h3>'
    featured += ''.join('<p>' + esc(text[lang]) + '</p>' for text in p['paragraphs'])
    for wp in p['work_packages']:
        featured += '<h4><a href="' + wp['url'] + '">' + esc(wp['name']) + '</a></h4><p>' + esc(wp['text'][lang]) + '</p>'
    featured += '<h4>' + ui['complementary_phds'] + '</h4><dl class="project-doctoral">'
    for student in p['doctoral']:
        featured += '<dt><a href="' + route('phd', lang) + '#' + slugify(student['name']) + '">' + esc(student['name']) + '</a></dt><dd>' + esc(student['text'][lang]) + '</dd>'
    featured += '</dl><p><a href="' + p.get('url_fr' if lang == 'fr' else 'url', p['url']) + '">' + ui['official_programme'] + '</a></p></article>'
    history = '<div class="project-history">'
    for p in data['historical']:
        history += '<article id="project-' + p['id'] + '"><h3>' + esc(p['name']) + '</h3>'
        if p.get('period'):
            history += '<p class="meta">' + ui['project_period'] + ': ' + esc(p['period']) + '</p>'
        history += '<p>' + esc(p['context'][lang]) + '</p>'
        if p.get('contribution'):
            history += '<p><span class="contribution-label">' + ui['my_contribution'] + ':</span> ' + esc(p['contribution'][lang]) + '</p>'
        history += '<p><a href="' + p['url'] + '">' + ui['project_source'] + '</a></p></article>'
    return featured, history + '</div>'


def render_site(bibliography=None):
    pages = load('pages.json')
    main_pages = sorted((p for p in pages if 'nav_order' in p), key=lambda p: p['nav_order'])
    selected = load('selected-publications.json')
    bibliography = load('bibliography.json') if bibliography is None else bibliography
    selected_titles = {title_key(r['title']) for r in selected}
    selected_dois = {doi(r.get('doi')) for r in selected if r.get('doi')}
    further = [r for r in bibliography if title_key(r['title']) not in selected_titles and (not r.get('doi') or doi(r['doi']) not in selected_dois)]
    phd = load('doctoral-research.json')
    project_data = load('projects.json')
    locales = load('locales.json')
    mapping = translations()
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
    for lang in LANGUAGES:
        ui = locales[lang]
        tr = lambda value: translate(value, lang, mapping)
        featured, historical = projects(project_data, lang, ui)
        for p in pages:
            metadata = p if lang == 'en' else p['fr']
            template_name = (p['slug'] or 'home') + ('.' + lang if p.get('localized_template') else '') + '.html'
            content = (ROOT / 'templates/pages' / template_name).read_text()
            if not p.get('localized_template'):
                content = localize_html(content, lang, mapping)
            # Keep editorial internal links within the selected language. Assets and
            # the separate Baskwave Studio project always keep their original URLs.
            if lang == 'fr' and not p.get('localized_template'):
                content = re.sub(r'href="(/(?:research|phd|publications|teaching|leadership|service|about)/[^\"]*)"', r'href="/fr\1"', content)
            slots = {
                'HOME_PUBLICATIONS': render([selected[i] for i in [0, 1, 2, 3, 6, 8]], lang=lang),
                'SELECTED_PUBLICATIONS': render(selected, lang=lang), 'BIBLIOGRAPHY': render(further, lang=lang),
                'CURRENT_PHD': doctoral(phd['current'], True, lang, tr, ui), 'COMPLETED_PHD': doctoral(phd['completed'], False, lang, tr, ui),
                'PREVIOUS_PHD': ''.join('<p>' + esc(r['name']) + ' — ' + esc(tr(r['description'])) + '</p>' for r in phd['previous']),
                'FEATURED_PROJECT': featured, 'HISTORICAL_PROJECTS': historical,
            }
            for key, value in slots.items():
                content = content.replace('{{' + key + '}}', value)
            links = []
            if p['slug'] == 'research':
                links = [('phd', 'Encadrement doctoral' if lang == 'fr' else 'PhD Supervision'), ('publications', 'Publications')]
            elif p['slug'] == 'phd':
                links = [('perspectives/training-researchers', 'Former des chercheurs, pas seulement produire de la recherche' if lang == 'fr' else 'Training Researchers, Not Just Producing Research')]
            if links:
                quick_links = '<div class="section-links">' + ''.join('<a href="' + route(slug, lang) + '">' + esc(label) + '</a>' for slug, label in links) + '</div>'
                content = content.replace('</h1>', '</h1>' + quick_links, 1)
            headings = []
            def heading(match):
                title = match[1]
                anchor = slugify(title)
                headings.append((anchor, title))
                return f'<h2 id="{anchor}">{title}</h2>'
            content = re.sub(r'<h2>(.*?)</h2>', heading, content)
            if p['slug']:
                toc = '<nav class="page-nav" aria-label="' + ui['on_this_page'] + '"><span>' + ui['on_this_page'] + '</span>' + ''.join(f'<a href="#{anchor}">{title}</a>' for anchor, title in headings) + '</nav>'
                if headings and not p['slug'].startswith('perspectives/'):
                    content = content.replace('</h1>', '</h1>' + toc, 1)
                marker = '<div class="eyebrow">' + tr('Academic profile') + '</div>'
                content = content.replace(marker, '<a class="breadcrumb" href="' + route(lang=lang) + '">' + ui['home'] + '</a><span class="eyebrow">' + tr('Academic profile') + '</span>')
            nav = ''.join('<a href="' + route(item['slug'], lang) + '"' + (' aria-current="page"' if item['slug'] == p['slug'] else ' aria-current="location"' if item['slug'] == p.get('nav_parent') else '') + '>' + esc((item if lang == 'en' else item['fr'])['label']) + '</a>' for item in main_pages)
            language_nav = '<nav class="language-nav" aria-label="' + ui['language'] + '">' + ''.join('<a href="' + route(p['slug'], code) + '" lang="' + code + '" hreflang="' + code + '" aria-label="' + code.upper() + ' — ' + locales[code]['language_name'] + '"' + (' aria-current="true"' if code == lang else '') + '>' + code.upper() + '</a>' for code in LANGUAGES) + '</nav>'
            alternates = ''.join('<link rel="alternate" hreflang="' + code + '" href="' + CANONICAL.rstrip('/') + route(p['slug'], code) + '">\n' for code in LANGUAGES)
            alternates += '<link rel="alternate" hreflang="x-default" href="' + CANONICAL.rstrip('/') + route(p['slug']) + '">'
            profile = load('profile.json')
            profile.update(url=CANONICAL.rstrip('/') + route(lang=lang), inLanguage=lang)
            if lang == 'fr':
                profile['mainEntity']['jobTitle'] = tr(profile['mainEntity']['jobTitle'])
            values = {
                'LANG': lang, 'TITLE': esc(metadata['title']), 'DESCRIPTION': esc(metadata['description']), 'URL': CANONICAL.rstrip('/') + route(p['slug'], lang),
                'ALTERNATES': alternates, 'OG_LOCALE': 'fr_FR' if lang == 'fr' else 'en_GB', 'OG_OTHER_LOCALE': 'en_GB' if lang == 'fr' else 'fr_FR',
                'NAVIGATION': nav, 'LANGUAGE_NAV': language_nav, 'CONTENT': content, 'LOGOS': ''.join(logos),
                'HOME_URL': route(lang=lang), 'SKIP': esc(ui['skip']), 'TAGLINE': esc(ui['tagline']), 'MAIN_NAV': esc(ui['main_nav']), 'CONTACT': esc(ui['contact']), 'AFFILIATIONS': esc(ui['affiliations']), 'BACK_TOP': esc(ui['back_top']),
                'STRUCTURED_DATA': '<script type="application/ld+json">' + json.dumps(profile, ensure_ascii=False).replace('<', '\\u003c') + '</script>' if not p['slug'] else '',
            }
            result = base
            for key, value in values.items():
                result = result.replace('{{' + key + '}}', value)
            if re.search(r'{{[A-Z_]+}}', result):
                raise ValueError('Unresolved template slot')
            outputs[ROOT / route(p['slug'], lang).strip('/') / 'index.html'] = result
    # One shared, language-independent citation export per work.
    for r in further + selected:
        outputs[ROOT / 'publications/bibtex' / (citation_id(r) + '.bib')] = bibtex(r)
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    for lang in LANGUAGES:
        for p in pages:
            xml += '  <url><loc>' + CANONICAL.rstrip('/') + route(p['slug'], lang) + '</loc>'
            for code in (*LANGUAGES, 'x-default'):
                xml += '<xhtml:link rel="alternate" hreflang="' + code + '" href="' + CANONICAL.rstrip('/') + route(p['slug'], 'en' if code == 'x-default' else code) + '"/>'
            xml += '</url>\n'
    outputs[ROOT / 'sitemap.xml'] = xml + '</urlset>\n'
    return outputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Fail if generated files are stale')
    args = parser.parse_args()
    outputs = render_site()
    stale = [p for p, text in outputs.items() if not p.exists() or p.read_text() != text]
    if args.check:
        if stale:
            print('Regenerate with python3 scripts/build_site.py: ' + ', '.join(str(p.relative_to(ROOT)) for p in stale), file=sys.stderr)
            return 1
    else:
        for p in stale:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(outputs[p])
    return 0


if __name__ == '__main__':
    sys.exit(main())
