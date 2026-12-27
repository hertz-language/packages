import { defineConfig } from 'astro/config';

const repository = process.env.GITHUB_REPOSITORY?.split('/')[1] ?? 'packages';
const isProjectPages = process.env.GITHUB_ACTIONS === 'true' && !process.env.SPECTRUM_CUSTOM_DOMAIN;

export default defineConfig({
  site: process.env.SITE_URL ?? 'https://hertz-language.github.io',
  base: isProjectPages ? `/${repository}` : '/',
  output: 'static',
  build: { assets: 'assets' },
});
