# Briefbilt — static copy for GitHub Pages

This folder is the whole site as plain files. No server, no build step at the host,
no server functions: everything runs in the browser and every path is relative, so it
works at `pricebilt.info/briefbilt/`.

## What to upload

Upload **everything in this folder**, keeping the layout:

- `index.html` — landing page
- `pricing.html` — pricing page (both Stripe links are live on it)
- `analyse.html` — the analyser, runs entirely in the browser
- `assets/` — the JavaScript and CSS the pages need (upload the whole folder)
- `favicon.png`

## Where to put it

In your GitHub Pages repository, create a folder called `briefbilt` at the top level
of the repo (the branch Pages serves) and upload the files above **inside** it:

```
<your-pages-repo>/
  briefbilt/
    index.html
    pricing.html
    analyse.html
    favicon.png
    assets/...
```

The site is then at `https://pricebilt.info/briefbilt/` and the pages link to each
other by file name (`pricing.html`, `analyse.html`), so no routing rules are needed.
No `.nojekyll` file is required — nothing here starts with an underscore.

## Changing the contact email

The buyer-facing address is one line: `CONTACT_EMAIL` in `static-src/src/config.ts`.
It appears on the pricing page and in the pricing footer. After changing it, rebuild
from the `site` folder:

```
bunx vite build --config static-src/vite.config.ts
```

That regenerates this folder from `static-src/`.
