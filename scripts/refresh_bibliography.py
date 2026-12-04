"""Fetch both public services before replacing the verified bibliography snapshot."""
import html
import json
import os
import re
import tempfile
import time
import unicodedata
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
ORCID = '0000-0003-2947-9150'


def fetch(url):
    for attempt in range(3):
        try:
            request = Request(url, headers={'Accept': 'application/json', 'User-Agent': 'AcademicBibliography/1.1 (https://jbourcie.github.io/)'})
            with urlopen(request, timeout=45) as response:
                return json.load(response)
        except (HTTPError, URLError, TimeoutError) as error:
            if isinstance(error, HTTPError):
                error.close()
            if isinstance(error, HTTPError) and error.code not in (429, 500, 502, 503, 504):
                raise
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def first(value):
    return value[0] if isinstance(value, list) and value else (value if isinstance(value, str) else '')


def doi(value):
    return re.sub(r'^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)', '', str(value or '').strip(), flags=re.I).lower()


def title_key(value):
    return ''.join(c for c in unicodedata.normalize('NFKD', value.casefold()) if c.isalnum() and not unicodedata.combining(c))


def validate(records):
    if not records:
        raise ValueError('Empty publication response')
    for r in records:
        if not isinstance(r.get('title'), str) or not r['title'].strip():
            raise ValueError('Missing publication title')
        if r.get('year') and not re.fullmatch(r'\d{4}', str(r['year'])):
            raise ValueError('Invalid publication year')
        if r.get('doi') and not re.fullmatch(r'10\.\d{4,9}/\S+', r['doi']):
            raise ValueError('Invalid DOI: ' + r['doi'])
        if not isinstance(r.get('authors', []), list) or not all(isinstance(a, str) for a in r.get('authors', [])):
            raise ValueError('Invalid authors')
    return records


def hal_records():
    out = []
    start = 0
    total = None
    while True:
        params = {'q': 'authIdHal_s:johann-bourcier', 'rows': 100, 'start': start, 'wt': 'json', 'sort': 'docid asc', 'fl': 'title_s,authFullName_s,producedDateY_i,uri_s,doiId_s,journalTitle_s,conferenceTitle_s,docType_s'}
        response = fetch('https://api.hal.science/search/?' + urlencode(params))['response']
        if total is None:
            total = response['numFound']
        elif response['numFound'] != total:
            raise RuntimeError('HAL changed during pagination; retry the refresh')
        docs = response['docs']
        if not docs:
            raise RuntimeError('Empty or incomplete HAL response')
        for d in docs:
            out.append({'title': first(d.get('title_s')), 'authors': d.get('authFullName_s', []), 'year': d.get('producedDateY_i'), 'venue': first(d.get('journalTitle_s')) or first(d.get('conferenceTitle_s')), 'doi': doi(first(d.get('doiId_s'))), 'hal': first(d.get('uri_s')), 'source': 'HAL'})
        start += len(docs)
        if start >= total:
            break
    return validate(out)


def orcid_records(known_records=None):
    out = []
    known_titles = {title_key(r['title']) for r in (known_records or [])}
    known_dois = {doi(r.get('doi')) for r in (known_records or []) if r.get('doi')}
    data = fetch('https://pub.orcid.org/v3.0/' + ORCID + '/works')
    for group in data['group']:
        summaries = group['work-summary']
        if not summaries:
            raise ValueError('Empty ORCID work group')
        w = summaries[0]
        date = w.get('publication-date') or {}
        ids = [external for summary in summaries for external in (summary.get('external-ids') or {}).get('external-id', [])]
        identifier = next((doi(x.get('external-id-value')) for x in ids if x.get('external-id-type') == 'doi' and x.get('external-id-relationship') == 'self'), '')
        title = w['title']['title']['value']
        authors = []
        work_url = ''
        if known_records is not None and title_key(title) not in known_titles and (not identifier or identifier not in known_dois):
            detail_url = 'https://pub.orcid.org/v3.0/' + ORCID + '/work/' + str(w['put-code'])
            detail = fetch(detail_url)
            if title_key(detail['title']['title']['value']) != title_key(title):
                raise ValueError('ORCID work detail does not match its summary')
            contributors = (detail.get('contributors') or {}).get('contributor', [])
            authors = [(c.get('credit-name') or {}).get('value', '') for c in contributors]
            authors = [name for name in authors if name]
            work_url = detail_url
        out.append({'title': title, 'authors': authors, 'year': (date.get('year') or {}).get('value'), 'venue': (w.get('journal-title') or {}).get('value', ''), 'doi': identifier, 'hal': '', 'source': 'ORCID', **({'metadata_source': work_url} if work_url else {})})
    return validate(out)


def merge(records):
    """Merge intersecting DOI/title groups, preserving richer HAL metadata."""
    groups = []
    for r in records:
        r = dict(r, doi=doi(r.get('doi')))
        keys = {('title', title_key(r['title']))}
        if r['doi']:
            keys.add(('doi', r['doi']))
        matches = [g for g in groups if g[0] & keys]
        if not matches:
            groups.append((keys, r))
            continue
        combined = set(keys)
        members = [r]
        for group in matches:
            combined.update(group[0])
            members.append(group[1])
            groups.remove(group)
        members.sort(key=lambda item: (item.get('source') == 'HAL', bool(item.get('authors'))), reverse=True)
        best = dict(members[0])
        for item in members[1:]:
            for k, v in item.items():
                if not best.get(k) and v:
                    best[k] = v
        groups.append((combined, best))
    return sorted((g[1] for g in groups), key=lambda r: (-int(r.get('year') or 0), r['title'].casefold()))


def citation_id(record):
    import hashlib
    key = doi(record.get('doi')) or title_key(record['title'])
    return 'work-' + hashlib.sha256(key.encode()).hexdigest()[:12]


def bibtex(record):
    """Export only known fields; do not infer a publication type from its title."""
    def escape(value):
        special = {'\\': r'\textbackslash{}', '{': r'\{', '}': r'\}', '%': r'\%', '&': r'\&', '_': r'\_', '#': r'\#', '$': r'\$'}
        return ''.join(special.get(char, char) for char in str(value))
    fields = {'title': record['title']}
    if record.get('authors'):
        fields['author'] = ' and '.join(record['authors'])
    for key, source in [('year', 'year'), ('howpublished', 'venue'), ('doi', 'doi'), ('url', 'hal')]:
        if record.get(source):
            fields[key] = doi(record[source]) if key == 'doi' else record[source]
    return '@misc{' + citation_id(record) + ',\n' + ',\n'.join('  ' + k + ' = {' + escape(v) + '}' for k, v in fields.items()) + '\n}\n'


def render(records, lang='en'):
    esc = lambda v: html.escape(str(v or ''), quote=True)
    parts = ['<ol class="bibliography">']
    for r in records:
        links = []
        identifier = doi(r.get('doi'))
        if identifier:
            links.append('<a href="https://doi.org/' + esc(quote(identifier, safe='/()')) + '">DOI</a>')
        if r.get('hal', '').startswith('https://'):
            links.append('<a href="' + esc(r['hal']) + '">HAL</a>')
        if not links and r.get('source') == 'ORCID':
            links.append('<a href="https://orcid.org/' + ORCID + '">ORCID</a>')
        links.append('<a href="/publications/bibtex/' + citation_id(r) + '.bib" download>BibTeX</a>')
        authors = []
        for author in r.get('authors', []):
            name = esc(author)
            if title_key(author) in {'johannbourcier', 'johanbourcier', 'jbourcier', 'bourcierj', 'bourcierjohann', 'bourcierjohan'}:
                name = '<strong>' + name + '</strong>'
            authors.append(name)
        author_stop = '' if authors and r['authors'][-1].rstrip().endswith(('.', '?', '!')) else '.'
        author_list = '<span class="citation-authors">' + ', '.join(authors) + author_stop + '</span> ' if authors else ''
        title_stop = '' if r['title'].rstrip().endswith(('.', '?', '!')) else '.'
        meta = ' · '.join(esc(x) for x in [r.get('venue'), r.get('year')] if x)
        parts.append('<li data-citation="' + citation_id(r) + '"><p>' + author_list + '<span class="citation-title">' + esc(r['title']) + title_stop + '</span> <span class="citation-venue">' + meta + '.</span> <span class="publication-links">' + ' · '.join(links) + '</span></p></li>')
    return '\n'.join(parts) + '</ol>'


def atomic_write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        handle.write(text)
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def main():
    # Complete retrieval, validation and rendering before the first write.
    hal = hal_records()
    orcid = orcid_records(hal)
    records = merge(hal + orcid)
    try:
        from .build_site import render_site
    except ImportError:
        from build_site import render_site
    outputs = render_site(bibliography=records)
    outputs[ROOT / 'data/bibliography.json'] = json.dumps(records, ensure_ascii=False, indent=2) + '\n'
    for path, text in outputs.items():
        if not path.exists() or path.read_text() != text:
            atomic_write(path, text)
    print(f'Refreshed {len(records)} publications ({len(hal)} HAL records, {len(orcid)} ORCID groups).')


if __name__ == '__main__':
    main()
