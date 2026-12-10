# Johann Bourcier — academic website

Twenty-two static pages: eleven English pages at the root and their complete French counterparts under `/fr/`. The site uses semantic HTML, local images, system fonts and CSS; visitors need no JavaScript or third-party requests. Canonical origin: https://jbourcie.github.io/.

## Edit and generate

Keep validated scientific and teaching prose in `templates/pages/`. Shared navigation, metadata and the footer live in `templates/base.html`. Do not edit the generated `index.html` files directly.

Structured sources:

- `data/pages.json`: the page identities and main navigation grouping and their English/French navigation labels and SEO metadata.
- `data/locales.json`: shared interface labels.
- `data/translations.fr.json`: reviewed local translations of editorial text, doctoral topics and descriptions. French generation fails if a translation is missing; there is no silent English fallback.
- `data/projects.json`: shared current/historical project records, bilingual descriptions, verified periods and official links.
- `data/profile.json`: the Schema.org academic profile and identifiers.
- `data/selected-publications.json`: curated publications, verified DOI, author lists and Crossref evidence.
- `data/doctoral-research.json`: current, completed and previous doctoral research.
- `data/bibliography.json`: the last successful HAL/ORCID snapshot.
- `data/asset-sources.json`: original supplied image paths, official institutional URLs and SHA-256 checksums.

With Python 3.10 or later:

```sh
python3 scripts/build_site.py
python3 scripts/build_site.py --check
python3 -m unittest discover -s tests -v
python3 -m http.server 8000
```

Open http://localhost:8000/. The same layout and page templates render both languages. The generator produces reciprocal language-switch links, canonical URLs, hreflang links (EN, FR and x-default), localized Open Graph metadata and the 22-URL sitemap from the same route inventory. Translation never runs in the visitor’s browser and uses no external service. GitHub Pages serves the committed HTML; `_config.yml` excludes authoring sources, tests and review artifacts from publication.

## Bibliography

```sh
python3 scripts/refresh_bibliography.py
```

Retrieves every page of the HAL author search and the public ORCID works groups. Both services must succeed, return nonempty data and pass metadata validation before any file is replaced. Transient errors are retried. DOI and normalized-title groups are merged, with HAL metadata preferred and missing DOI filled from ORCID. Six selected works appear on each home page; ten selected works appear once on each publications page, with remaining works below. The same compact renderer displays authors, the unchanged original title, venue and year, with Johann Bourcier’s name variants discreetly highlighted. DOI/HAL links are included when known. Shared local `.bib` downloads under `publications/bibtex/` export only verified fields as generic BibTeX `@misc` records, without guessing publication types. Selected metadata stays curated and is never overwritten by the refresh.

A live refresh retrieved 43 HAL records and 44 ORCID groups, merged into 52 works. ORCID detail records supply contributor lists for works absent from HAL, so every current citation has its source-provided authors. Their names are never expanded or invented. All ten selected DOI/title pairs were independently confirmed against Crossref; see `docs/bibliography-verification.json`. The public ORCID person record confirms the name and identifier. Institutional and identifier link checks are in `docs/institutional-links-verification.json`.

The weekly workflow runs from the default branch after publication. It proposes changes in a PR and never merges or pushes changes directly to the default branch. The repository setting **Allow GitHub Actions to create and approve pull requests** was checked and is enabled; no approval or automatic merging is configured by this workflow. An open bibliography PR pauses further proposals. Bot-created PRs using `GITHUB_TOKEN` do not start a separate PR-triggered workflow; the refresh job runs Python checks itself. Run **Site checks** manually on its branch for visual review if needed.

## Visual and accessibility review

Node 24 is needed only for development tests:

```sh
npm ci
npx playwright install chromium
npm run test:visual
```

For an existing local Chrome installation:

```sh
PLAYWRIGHT_CHROME_EXECUTABLE='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' npm run test:visual
```

The test starts and stops its own loopback server on port 8765. It visits all twenty-two pages at desktop (1440 × 1000), tablet (820 × 1180) and mobile (390 × 844) sizes, checks images, browser errors, overflow, navigation and WCAG A/AA rules with axe. Additional checks cover keyboard skip links, 320px width with 200% text and navigation and equivalent-page language switching without JavaScript. Every page is tested in both directions for EN/FR switching; metadata and a sample BibTeX download are checked as well. These automated checks supplement human visual and assistive-technology review.

Open `test-results/index.html` for the gallery of 66 full-page screenshots and `test-results/report.json` for results. The **Site checks** workflow uploads the same gallery as the `academic-site-visual-review` artifact. Representative EN/FR home, research and publications captures are in `docs/previews/`.

## Collaborative project evidence

EDT is the featured current programme. Official PC1 CATALYST / WP1 “Interface for Hybridization(s)” and PC2 DTCOMPOSE names are linked, together with the complementary doctoral work and collaborations with Inria Rennes and Inria Nice. VerdiNum and HydroModPy retain their approved English content as complementary activities. Nine historical projects have a consistent presentation and official or institutional links; personal tasks or coordination roles are only shown when supported. See `docs/project-verification.md` and `docs/project-link-checks.json`.

## Deployment safeguards

Use PR #1 on `feat/academic-website` for this change. Do not merge before human validation. `app-ads.txt` must remain byte-for-byte identical (SHA-256 `92771cbe86a8a453d504ced661d38c415a9197d2eeea5969c9bf9da357ec3ead`). Preserve the `/baskwave.studio/` URL and never modify that separate repository. See `CONTENT_REVIEW.md` for the review record.

## Perspectives

Long-form essays use explicit `.en.html` and `.fr.html` templates under `templates/pages/perspectives/`; both are rendered through the shared generator, with reciprocal language links and canonical URLs. The six main navigation entries are configured by `nav_order`, with preserved secondary routes grouped using `nav_parent`.
