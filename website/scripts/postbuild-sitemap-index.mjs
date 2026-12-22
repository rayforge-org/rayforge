// Post-build step: turn the generated sitemap.xml into a sitemap index that
// points at the Docusaurus sitemap (moved to sitemap-pages.xml) and the shop
// sitemap at https://rayforge.org/shop/sitemap.xml. Search engines then see
// one index for the whole rayforge.org origin (site + shop).
import fs from 'node:fs';
import path from 'node:path';

const buildDir = path.resolve('build');
const pagesSitemap = path.join(buildDir, 'sitemap.xml');
const indexSitemap = path.join(buildDir, 'sitemap-index.xml');

if (!fs.existsSync(pagesSitemap)) {
  console.warn('[postbuild-sitemap-index] build/sitemap.xml missing, skipping');
  process.exit(0);
}

// Move the Docusaurus page sitemap and keep an index at /sitemap.xml
fs.renameSync(pagesSitemap, path.join(buildDir, 'sitemap-pages.xml'));

const index = `<?xml version="1.0" encoding="UTF-8"?>
<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <sitemap>
    <loc>https://rayforge.org/sitemap-pages.xml</loc>
  </sitemap>
  <sitemap>
    <loc>https://rayforge.org/shop/sitemap.xml</loc>
  </sitemap>
</sitemapindex>
`;
fs.writeFileSync(indexSitemap, index);
fs.copyFileSync(indexSitemap, pagesSitemap);
console.log('[postbuild-sitemap-index] wrote sitemap index');
