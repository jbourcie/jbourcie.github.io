# Pre-publication review

The owner confirmed that the scientific, teaching and biographical editorial content in this branch had already been validated. That prose is retained in `templates/pages/`; this finalisation changes presentation, generation and verified bibliography metadata.

## Completed

- Local original logos for UPPA, LIUPPA, ISA and ISA NUM, downloaded from official UPPA sites. Public portrait of Johann Bourcier from the INRAE Agroécologie et Numérique 2025 speaker profile. Source URLs and checksums: `data/asset-sources.json`. The available portrait is 244 × 244 pixels and is displayed at no more than its native width.
- Serif headings, navy and turquoise palette, personal home presentation, shared eight-page navigation, current-page markers and section anchors. English remains primary; the concise French biography remains on About.
- Ten selected titles and DOI verified against Crossref, with author lists and source URLs recorded. The selected titles and venue labels remain as validated. HydroModPy's registered author spelling “Johan Bourcier” is retained in that citation rather than silently altered. The HAL authority record lists both Johan and Johann variants.
- Live HAL and ORCID retrieval: 43 HAL records plus 44 ORCID groups, deduplicated to 52 works. Failures leave the previous snapshot and HTML untouched. Refreshes propose PRs for review rather than publishing automatically.
- Data-driven generation of page metadata, navigation, profile JSON-LD, selected publications, bibliography, all doctoral lists and sitemap. Validated prose stays in authoring templates. No repeated works between selected and further publications on the publications page.
- All four institutional sites respond successfully. ORCID's public person record confirms Johann Bourcier / 0000-0003-2947-9150. HAL confirms the johann-bourcier identifier. IdRef and VIAF resolve. The IdRef RDF authority record independently confirms the ISNI, ORCID, HAL and VIAF identifiers. The ISNI website itself rejects automated access with HTTP 403; its identifier is verified through IdRef. See `docs/institutional-links-verification.json`.
- Python regression tests and Playwright review of all eight pages at three viewport sizes, plus axe accessibility checks, keyboard navigation, 320px width, 200% text and no-JavaScript navigation. Full captures and report are produced under `test-results/` and uploaded by CI.
- Consistent canonical URLs, sitemap, robots, descriptions, Open Graph metadata and local assets. Authoring sources are excluded from the published Jekyll output.

## Editorial boundaries retained

- Sterenn Roux's defence and Caleb Fonyuy-Asheri Suuynyuy's examination remain scheduled; no automatic status transition based on the calendar.
- No CTI 2026 accreditation outcome is added, no dates are invented for the CIF Pau committee or ESIR council mandate, and no active ANIME-WATER involvement is asserted.
- One necessary factual correction: Hiba Awad’s 2025 examination institution is IMT Atlantique, as recorded by IdRef/theses.fr (2025IMTA0468), replacing Nantes Université.
- Co-supervision information is retained as validated. No unverified affiliations or thesis manuscript URLs are added.

## Human validation

Review the portrait choice, logos and page captures before merging PR #1. Automated accessibility results do not replace a screen-reader review. Actions PR creation permissions were checked and are already enabled. No merge or production deployment is performed by this finalisation.

`app-ads.txt` remains byte-for-byte identical, and the separate Baskwave Studio project and its URL are preserved.
