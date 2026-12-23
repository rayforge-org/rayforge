// Docusaurus post-build plugin: replace the root build/sitemap.xml with a
// sitemap index pointing at the Docusaurus page sitemap (renamed to
// sitemap-pages.xml) and the shop sitemap at /shop/sitemap.xml.
// Locale builds (build/<locale>) keep their own sitemap.xml untouched.
const fs = require('node:fs');
const path = require('node:path');

module.exports = function sitemapIndexPlugin() {
  return {
    name: 'sitemap-index',
    async postBuild({ outDir }) {
      // Only rewrite the root build output, not per-locale subdirectories.
      if (path.basename(path.resolve(outDir)) !== 'build') {
        return;
      }
      const pagesSitemap = path.join(outDir, 'sitemap.xml');
      if (!fs.existsSync(pagesSitemap)) {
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
