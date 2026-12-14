# Stampedia

An interactive stamp archive presented as a digital scrapbook. Explore the spatial gallery, browse and filter the Museum, or turn to Analytics for regional, thematic, and denomination comparisons.

## Run locally

Requires Python 3.12. From the project folder:

```sh
python3 scripts/build.py
python3 -m http.server 8000 --directory _site
```

Open `http://localhost:8000/`. The build creates the web-ready page in `_site`.

## Publish on GitHub Pages

Push the project files to the `main` branch, then select **GitHub Actions** as the source in **Settings → Pages**. Use **Actions → Build and deploy Stampedia** to view the build or run it manually.

## Project files

- `index.html`: album layout, styles, interactions, and embedded archive records.
- `stamps_clean.json`: source catalogue data.
- `image_cache.json`: optional reviewed image overrides by record fingerprint.
- `scripts/build.py`: prepares the site for publication.
- `.github/workflows/pages.yml`: validates, builds, and deploys the site.

The gallery loads 72 images per field. Catalogue thumbnails are served by Colnect; the build does not call the Colnect API. Denominations in Analytics use approximate fixed HKD conversion rates. The timeline is a curated selection, not a comprehensive event record.
