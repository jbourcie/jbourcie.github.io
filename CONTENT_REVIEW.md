# Pre-publication review

The owner confirmed that the scientific, teaching and biographical editorial content in this branch had already been validated. That prose is retained in `templates/pages/`; this finalisation changes presentation, generation and verified bibliography metadata.

## Completed

- Original portrait (1134 × 2016) and ISA school logo supplied as local files, integrated byte-for-byte. UPPA, LIUPPA and ISA NUM logos downloaded from official UPPA sites. Source paths, URLs and checksums: `data/asset-sources.json`. The original files are preserved; the portrait framing is set with CSS.
- Serif headings, navy and turquoise palette, personal home presentation, shared eight-page navigation, current-page markers and section anchors. English remains primary. A complete French version of all eight pages is now generated under `/fr/`, with direct reciprocal language switching, shared scientific data and local editorial translations. The short French biography remains available on the English About page.
- Ten selected titles and DOI verified against Crossref, with author lists and source URLs recorded. The selected titles and venue labels remain as validated. HydroModPy's registered author spelling “Johan Bourcier” is retained in that citation rather than silently altered. The HAL authority record lists both Johan and Johann variants.
- Live HAL and ORCID retrieval: 43 HAL records plus 44 ORCID groups, deduplicated to 52 works. Failures leave the previous snapshot and HTML untouched. Refreshes propose PRs for review rather than publishing automatically.
- Data-driven generation of page metadata, navigation, profile JSON-LD, selected publications, bibliography, all doctoral lists and sitemap. Validated prose stays in authoring templates. No repeated works between selected and further publications on either publications page. Compact citations include source-provided authors and local shared BibTeX downloads.
- All four institutional sites respond successfully. ORCID's public person record confirms Johann Bourcier / 0000-0003-2947-9150. HAL confirms the johann-bourcier identifier. IdRef and VIAF resolve. The IdRef RDF authority record independently confirms the ISNI, ORCID, HAL and VIAF identifiers. The ISNI website itself rejects automated access with HTTP 403; its identifier is verified through IdRef. See `docs/institutional-links-verification.json`.
- Python regression tests and Playwright review of all sixteen pages at three viewport sizes, plus axe accessibility checks, keyboard navigation, 320px width, 200% text and no-JavaScript navigation. Full captures and report are produced under `test-results/` and uploaded by CI.
- Consistent canonical URLs, reciprocal EN/FR/x-default hreflang links, the 16-URL sitemap, robots, localized descriptions, Open Graph metadata and local assets. Authoring sources are excluded from the published Jekyll output.

## Editorial boundaries retained

- Sterenn Roux's defence and Caleb Fonyuy-Asheri Suuynyuy's examination remain scheduled; no automatic status transition based on the calendar.
- No CTI 2026 accreditation outcome is added, no dates are invented for the CIF Pau committee or ESIR council mandate, and no active ANIME-WATER involvement is asserted.
- One necessary factual correction: Hiba Awad’s 2025 examination institution is IMT Atlantique, as recorded by IdRef/theses.fr (2025IMTA0468), replacing Nantes Université.
- Co-supervision information is retained as validated. No unverified affiliations or thesis manuscript URLs are added.

## Human validation

Review the portrait choice, logos and page captures before merging PR #1. Automated accessibility results do not replace a screen-reader review. Actions PR creation permissions were checked and are already enabled. No merge or production deployment is performed by this finalisation.

`app-ads.txt` remains byte-for-byte identical, and the separate Baskwave Studio project and its URL are preserved.

## Bilingual and project iteration

EDT now has a substantial featured presentation. PC1 CATALYST, WP1 “Interface for Hybridization(s)” and PC2 DTCOMPOSE were checked against the programme’s official pages. UPPA’s institutional WP1 leadership is distinguished from the owner’s contribution; no national coordination role is claimed. Adam Dhainy and Jad El Khazzaka connect the configuration/efficiency and validity/composition research respectively, with Inria Rennes and Inria Nice.

The validated VerdiNum and HydroModPy English prose is retained unchanged. Historical periods refer explicitly to projects, not personal appointment dates. Specific personal contributions are only included where supported. Official and institutional evidence is recorded in `docs/project-verification.md`. All publication titles remain in their original language in both versions. ORCID-only author lists are retrieved from the detailed source records.
