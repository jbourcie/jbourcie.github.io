import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from scripts import refresh_bibliography as bib


class BibliographyTests(unittest.TestCase):
    def test_fetch_retries_transient_errors(self):
        from unittest.mock import MagicMock
        response = MagicMock()
        response.__enter__.return_value.read.return_value = b'{"ok": true}'
        with patch.object(bib, 'urlopen', side_effect=[HTTPError('https://example.test', 503, 'Unavailable', {}, None), response]) as request, patch.object(bib.time, 'sleep'):
            self.assertEqual(bib.fetch('https://example.test'), {'ok': True})
            self.assertEqual(request.call_count, 2)

    def test_merge_enriches_hal_and_handles_bridging_duplicates(self):
        records = [
            {'title': 'Café systems', 'doi': '', 'source': 'HAL', 'authors': ['A'], 'year': 2024},
            {'title': 'Different title', 'doi': 'https://doi.org/10.1234/TEST', 'source': 'ORCID', 'year': '2024'},
            {'title': 'Cafe systems', 'doi': 'doi:10.1234/test', 'source': 'ORCID'},
        ]
        merged = bib.merge(records)
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0]['authors'], ['A'])
        self.assertEqual(merged[0]['doi'], '10.1234/test')
        self.assertEqual(merged[0]['source'], 'HAL')

    def test_hal_pagination(self):
        doc = lambda title: {'title_s': [title], 'authFullName_s': ['Author'], 'producedDateY_i': 2026}
        with patch.object(bib, 'fetch', side_effect=[{'response': {'numFound': 2, 'docs': [doc('First')]}}, {'response': {'numFound': 2, 'docs': [doc('Second')]}}]) as fetch:
            self.assertEqual(len(bib.hal_records()), 2)
            self.assertIn('start=1', fetch.call_args[0][0])
        with patch.object(bib, 'fetch', side_effect=[{'response': {'numFound': 2, 'docs': [doc('First')]}}, {'response': {'numFound': 2, 'docs': []}}]):
            with self.assertRaises(RuntimeError):
                bib.hal_records()

    def test_orcid_other_summary_doi_and_null_dates(self):
        summary = {'title': {'title': {'value': 'Work'}}, 'publication-date': None, 'journal-title': None, 'external-ids': None}
        secondary = {'external-ids': {'external-id': [{'external-id-type': 'doi', 'external-id-value': '10.1234/work', 'external-id-relationship': 'self'}]}}
        with patch.object(bib, 'fetch', return_value={'group': [{'work-summary': [summary, secondary]}]}):
            self.assertEqual(bib.orcid_records()[0]['doi'], '10.1234/work')

    def test_orcid_contributors_only_for_unmatched_works(self):
        summary = {'put-code': 7, 'title': {'title': {'value': 'Work'}}, 'external-ids': None}
        detail = {'title': {'title': {'value': 'Work'}}, 'contributors': {'contributor': [{'credit-name': {'value': 'Bourcier, J.'}}, {'credit-name': {'value': 'Other, A.'}}]}}
        with patch.object(bib, 'fetch', side_effect=[{'group': [{'work-summary': [summary]}]}, detail]) as fetch:
            record = bib.orcid_records([])[0]
            self.assertEqual(record['authors'], ['Bourcier, J.', 'Other, A.'])
            self.assertEqual(fetch.call_count, 2)
            self.assertTrue(record['metadata_source'].endswith('/work/7'))
        with patch.object(bib, 'fetch', return_value={'group': [{'work-summary': [summary]}]}) as fetch:
            bib.orcid_records([{'title': 'Work', 'authors': ['Known author']}])
            self.assertEqual(fetch.call_count, 1)

    def test_citation_export_and_author_highlight(self):
        record = {'title': 'Models {A} & B', 'authors': ['Bourcier, J.', 'Someone Else'], 'doi': '10.1234/abc', 'year': 2026}
        export = bib.bibtex(record)
        self.assertIn(r'title = {Models \{A\} \& B}', export)
        self.assertIn('author = {Bourcier, J. and Someone Else}', export)
        markup = bib.render([record])
        self.assertIn('<strong>Bourcier, J.</strong>', markup)
        self.assertNotIn('<strong>Someone Else</strong>', markup)
        self.assertIn(bib.citation_id(record) + '.bib', markup)

    def test_upstream_failure_preserves_every_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'snapshot').write_text('previous successful snapshot')
            with patch.object(bib, 'ROOT', root), patch.object(bib, 'hal_records', return_value=[{'title': 'Valid'}]), patch.object(bib, 'orcid_records', side_effect=ValueError('upstream unavailable')):
                with self.assertRaises(ValueError):
                    bib.main()
            self.assertEqual(list(root.iterdir()), [root / 'snapshot'])
            self.assertEqual((root / 'snapshot').read_text(), 'previous successful snapshot')

    def test_validation_and_escaping(self):
        for records in [[], [{'title': ''}], [{'title': 'Title', 'doi': 'invalid'}], [{'title': 'Title', 'year': 'bad'}]]:
            with self.assertRaises(ValueError):
                bib.validate(records)
        markup = bib.render([{'title': '<script>', 'authors': ['<author>'], 'hal': 'javascript:alert(1)'}])
        self.assertIn('&lt;script&gt;', markup)
        self.assertIn('&lt;author&gt;', markup)
        self.assertNotIn('javascript:', markup)


if __name__ == '__main__':
    unittest.main()
