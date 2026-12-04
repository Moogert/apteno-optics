# Apteno Optics website

Static HTML5 site for GitHub Pages. The page uses relative asset paths, so it works from `https://moogert.github.io/apteno-optics/`.

## Publish

The separate repository already exists at `https://github.com/Moogert/apteno-optics`. From this directory, push the committed `main` branch with `git push -u origin main` in your own terminal. Then choose **Settings → Pages → Deploy from a branch → main → /(root)** in that repository.

The contact form uses the hosted Tally form. It accepts optional photos or a short video; the page also links directly to the form if the embed does not load.

## Basic HTML version

`basic/index.html` mirrors the homepage's service and contact copy with system fonts, simple inline CSS, and no JavaScript or embedded form. It links to Tally and gives email as a fallback. Run `python tools/build-basic.py` after editing the homepage and commit the generated file with the change. GitHub Pages serves static files, so the basic page is regenerated at build time rather than pulling text in the visitor's browser.

JetBrains Mono and Fira Mono font files are self-hosted under their Open Font Licenses in `assets/fonts/`. Original HTML5 UP Landed attribution and license are retained in the footer and `LICENSE.txt`.
