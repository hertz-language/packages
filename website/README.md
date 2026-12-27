# Spectrum website

Astro static frontend for the Hertz Spectrum package registry.

## Development

```bash
cd website
npm install
npm run dev
```

## Build

```bash
cd website
npm run check
npm run build
```

The site reads package metadata from the repository's generated `../index/index.json` file. The Pages workflow regenerates indexes before building, then deploys `dist/` to GitHub Pages.

For the repository project site, Astro uses `/packages` as its production base path. Set `SPECTRUM_CUSTOM_DOMAIN=true` and configure `SITE_URL` if a custom domain is connected later.
