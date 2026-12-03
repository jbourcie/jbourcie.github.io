# Johann Bourcier — academic website

Eight static pages, responsive layout, canonical URLs and sitemap. Preview locally with `python3 -m http.server 8000` from the repository root. Run `python3 -m unittest discover -s tests` for site checks.

## Bibliography

Run `python scripts/refresh_bibliography.py` to retrieve HAL and ORCID records and update the static publications page. The scheduled workflow runs on the default branch after publication. Both upstream services must succeed before the snapshot is replaced. Selected publications and doctoral records have initial JSON inventories.

## Deployment safeguards

Preserve app-ads.txt byte-for-byte and the /baskwave.studio/ project URL. Review CONTENT_REVIEW.md before merging. The LIUPPA logo currently uses the official URL supplied by the site owner; migrate to a local asset when binary upload is available.
