import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

export default defineConfig({
  site: 'https://circuitcodex.com',
  output: 'static',
  // The print packs are the amp pages again, set out for paper.
  integrations: [sitemap({ filter: (page) => !page.endsWith('/print/') })],
});
