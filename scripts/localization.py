"""Local editorial translations; shared templates fail on untranslated French text."""
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def translations():
    return json.loads((ROOT / 'data/translations.fr.json').read_text())


def translate(text, lang, mapping=None):
    if lang == 'en' or not text:
        return text
    mapping = translations() if mapping is None else mapping
    if text not in mapping:
        raise ValueError('Missing French translation: ' + text)
    return mapping[text]


class LocalizedHTML(HTMLParser):
    def __init__(self, mapping):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.mapping = mapping

    def handle_starttag(self, tag, attrs):
        self.parts.append(self.get_starttag_text())

    def handle_startendtag(self, tag, attrs):
        self.parts.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        self.parts.append('</' + tag + '>')

    def handle_data(self, text):
        stripped = text.strip()
        if not stripped or re.fullmatch(r'{{[A-Z_]+}}', stripped):
            self.parts.append(text)
        else:
            value = translate(stripped, 'fr', self.mapping)
            self.parts.append(text[:len(text) - len(text.lstrip())] + html.escape(value, quote=False) + text[len(text.rstrip()):])

    def handle_comment(self, text):
        self.parts.append('<!--' + text + '-->')


def localize_html(content, lang, mapping=None):
    if lang == 'en':
        return content
    parser = LocalizedHTML(translations() if mapping is None else mapping)
    parser.feed(content)
    return ''.join(parser.parts)
