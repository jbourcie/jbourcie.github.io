# Validation record — bilingual / collaborative-project iteration

The sixteen-page site is ready for human review in PR #1. No merge or deployment was performed.

- 17 Python regression checks passed: original advertising file and image checksums; 16 routes and all local links/anchors/downloads; reciprocal language correspondence and hreflang; localized metadata and JSON-LD; generated files; the 16-URL sitemap; six and ten selected citations; shared scientific inventories and BibTeX files; bibliography pagination, retries, contributor retrieval and preservation after upstream failure. Missing French translations fail the build.
- 48 Playwright page/viewport checks passed in headless Chrome: 16 EN/FR pages at 1440 × 1000, 820 × 1180 and 390 × 844.
- Zero axe WCAG A/AA violations, horizontal overflows, broken images or browser errors in those 48 checks. These are automated findings, not a claim of full WCAG conformance.
- Equivalent-page language switching was exercised in both directions on every page at every viewport. Keyboard skip links, real navigation clicks, section anchors, 320px width with 200% text and navigation/language switching without JavaScript passed. Canonical URLs and hreflang targets were checked in the browser. Actual BibTeX downloads were opened and verified.
- The final live API refresh succeeded: 43 HAL records + 44 ORCID groups = 52 deduplicated works. All currently displayed works have source-provided author lists, including ten lists completed from ORCID work-detail records. No author name was invented or expanded.
- All 14 checked project/source URLs respond with HTTP 200. Exact project names, project periods and attribution boundaries are documented in the project evidence record.
- The original photograph, all four logos and `app-ads.txt` retain their exact bytes. Baskwave Studio is untouched and its project URL is retained on every language version.

[Visual test report](visual-test-report.json) · [Project evidence](project-verification.md) · [Project link checks](project-link-checks.json) · [Crossref evidence](bibliography-verification.json) · [Institutional and identifier checks](institutional-links-verification.json) · [Original image sources](../data/asset-sources.json)

| Page | English desktop capture | French desktop capture |
| --- | --- | --- |
| Home | [EN](previews/desktop-en-home.png) | [FR](previews/desktop-fr-home.png) |
| Research | [EN](previews/desktop-en-research.png) | [FR](previews/desktop-fr-research.png) |
| Publications | [EN](previews/desktop-en-publications.png) | [FR](previews/desktop-fr-publications.png) |

The local `test-results/index.html` gallery contains all 48 full-page captures, including the tablet/mobile versions. The Site checks workflow uploads the same gallery as the `academic-site-visual-review` artifact, with the JSON report and sample BibTeX downloads.

EDT is presented as the main collaboration; its verified institutional structure is kept distinct from personal responsibilities. VerdiNum and HydroModPy retain the approved English prose as complementary activities. Other validated editorial content is preserved in English and translated locally into French. Publication titles remain in their original language. Review translations, project emphasis and the visual presentation before merging.
