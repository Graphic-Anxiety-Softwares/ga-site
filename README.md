# ga-site

Public website of Graphic Anxiety Softwares. Static pages only: no forms, no scripts, no trackers.
`python tools/build.py` turns `tools/ventures.json` into `index.html` and one page per product in `p/`.
GitHub Pages serves it for free from `main` (the github-pages environment only allows `main`).
Brand files in `brand/` are vendored from ga-hq `kit/brand/` (see `brand/SOURCE.md`).
`python tools/check_site.py` checks every internal link and asset, banned strings and colour contrast.
Everything shown is in development; keep it that way until something truly ships.
