// Docusaurus post-build plugin: replace the root build/sitemap.xml with a
// sitemap index pointing at the Docusaurus page sitemap (renamed to
// sitemap-pages.xml) and the shop sitemap at /shop/sitemap.xml.
// Locale builds (build/<locale>) keep their own sitemap.xml untouched.
const fs = require('node:fs');
const path = require('node:path');

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

module.exports = function sitemapIndexPlugin() {
  return {
    name: 'sitemap-index',
    async postBuild({ outDir }) {
      // Only rewrite the root build output, not per-locale subdirectories.
      if (path.basename(path.resolve(outDir)) !== 'build') {
        return;
      }
      const pagesSitemap = path.join(outDir, 'sitemap.xml');
      // Docusaurus runs plugin postBuild hooks in parallel, so the sitemap
      // plugin may not have written its file yet. Wait briefly for it.
      for (let i = 0; i < 300 && !fs.existsSync(pagesSitemap); i += 1) {
        await sleep(100);
      }
      if (!fs.existsSync(pagesSitemap)) {
        console.warn('[sitemap-index] build/sitemap.xml never appeared; skipping');
        return;
      }
      fs.renameSync(pagesSitemap, path.join(outDir, 'sitemap-pages.xml'));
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
      fs.writeFileSync(pagesSitemap, index);
    },
  };
};
