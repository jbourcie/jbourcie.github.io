# Johann Bourcier — academic website

Eight English-first static pages with a concise French biography. The site uses semantic HTML, local images, system fonts and CSS; visitors need no JavaScript or third-party requests. Canonical origin: https://jbourcie.github.io/.

## Edit and generate

Keep validated scientific and teaching prose in `templates/pages/`. Shared navigation, metadata and the footer live in `templates/base.html`. Do not edit the generated `index.html` files directly.

Structured sources:

- `data/pages.json`: the eight routes, navigation labels and SEO metadata.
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

Open http://localhost:8000/. The generator also produces the sitemap from the same route inventory. GitHub Pages serves the committed HTML; `_config.yml` excludes authoring sources, tests and review artifacts from publication.

## Bibliography

```sh
python3 scripts/refresh_bibliography.py
```

Retrieves every page of the HAL author search and the public ORCID works groups. Both services must succeed, return nonempty data and pass metadata validation before any file is replaced. Transient errors are retried. DOI and normalized-title groups are merged, with HAL metadata preferred and missing DOI filled from ORCID. The ten selected works appear once on the publications page; remaining works appear below. Selected metadata stays curated and is never overwritten by the refresh.

A live refresh retrieved 43 HAL records and 44 ORCID groups, merged into 52 works. All ten selected DOI/title pairs were independently confirmed against Crossref; see `docs/bibliography-verification.json`. The public ORCID person record confirms the name and identifier. Institutional and identifier link checks are in `docs/institutional-links-verification.json`.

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

The test starts and stops its own loopback server on port 8765. It visits all eight pages at desktop (1440 × 1000), tablet (820 × 1180) and mobile (390 × 844) sizes, checks images, browser errors, overflow, navigation and WCAG A/AA rules with axe. Additional checks cover keyboard skip links, 320px width with 200% text and navigation without JavaScript. These automated checks supplement human visual and assistive-technology review.

Open `test-results/index.html` for the gallery of 24 full-page screenshots and `test-results/report.json` for results. The **Site checks** workflow uploads the same gallery as the `academic-site-visual-review` artifact. Representative review images are in `docs/previews/`.

## Deployment safeguards

Use PR #1 on `feat/academic-website` for this change. Do not merge before human validation. `app-ads.txt` must remain byte-for-byte identical (SHA-256 `92771cbe86a8a453d504ced661d38c415a9197d2eeea5969c9bf9da357ec3ead`). Preserve the `/baskwave.studio/` URL and never modify that separate repository. See `CONTENT_REVIEW.md` for the review record.
