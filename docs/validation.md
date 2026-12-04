# Validation record — 4 December 2026

The eight-page site is ready for human review in PR #1. No merge or deployment was performed.

- 11 Python regression checks passed: protected advertising file, routes and anchors, metadata, generated output, sitemap, bibliography deduplication, pagination, retries, malformed data and upstream-failure preservation.
- 24 Playwright page/viewport checks passed in headless Chrome: eight pages at 1440 × 1000, 820 × 1180 and 390 × 844.
- Zero axe WCAG A/AA violations, horizontal overflows, broken images or browser errors in those 24 checks. This is automated evidence, not a claim of full WCAG conformance.
- Keyboard skip links, real navigation clicks, section anchors, 320px width with 200% text and navigation without JavaScript passed.
- Actual live API refresh succeeded: 43 HAL records + 44 ORCID groups = 52 deduplicated works.
- The ten selected DOI/title pairs and author lists were verified with Crossref. The four institutional homepages respond with HTTP 200 after normal redirects. IdRef independently corroborates the public authority identifiers.
- `app-ads.txt` matches the original bytes and SHA-256. The Baskwave Studio repository is untouched; its project URL is retained on every page.

[Machine-readable visual report](visual-test-report.json) · [Crossref evidence](bibliography-verification.json) · [Institutional and identifier checks](institutional-links-verification.json) · [Original image sources](../data/asset-sources.json)

Home page previews: [desktop](previews/desktop-home.png), [tablet](previews/tablet-home.png), [mobile](previews/mobile-home.png).

The local `test-results/index.html` gallery contains all 24 full-page captures. The PR's Site checks workflow also uploads them as the `academic-site-visual-review` artifact, including the gallery and JSON report.

Human review should confirm the portrait choice, logos and visual presentation. The supplied original portrait is 1134 × 2016 pixels and is preserved byte-for-byte. No unverified credentials, publication metrics, affiliations or thesis manuscripts have been added. One sourced correction replaces Nantes Université with IMT Atlantique for Hiba Awad's 2025 examination.
