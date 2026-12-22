// Marks links to known affiliate networks with rel="sponsored nofollow noopener"
// and a trackable data attribute for Umami click events. Applies to Markdown
// and MDX content (blog posts, docs) without changing the visible text.
const AFFILIATE_HOSTS = [
  'aliexpress.com',
  's.click.aliexpress.com',
  'amazon.com',
  'amazon.de',
  'amzn.to',
  'sculpfun.com',
  'crealityfalcon.com',
];

const AFFILIATE_HOST_RE = new RegExp(
  `(^|\\.)(${AFFILIATE_HOSTS.map((h) => h.replace(/\./g, '\\.')).join('|')})$`,
  'i'
);

function isAffiliateUrl(url) {
  if (!url || !/^https?:\/\//i.test(url)) {
    return false;
  }
  try {
    return AFFILIATE_HOST_RE.test(new URL(url).hostname);
  } catch {
    return false;
  }
}

module.exports = function remarkAffiliate() {
  return (tree) => {
    const visit = (node) => {
      if (!node || typeof node !== 'object') {
        return;
      }
      if (node.type === 'link' && isAffiliateUrl(node.url)) {
        const data = node.data || (node.data = {});
        const props = data.hProperties || (data.hProperties = {});
        const rel = (props.rel || '').split(/\s+/).filter(Boolean);
        for (const token of ['sponsored', 'nofollow', 'noopener']) {
          if (!rel.includes(token)) {
            rel.push(token);
          }
        }
        props.rel = rel.join(' ');
        props.target = '_blank';
        props['data-affiliate'] = 'true';
      }
      if (Array.isArray(node.children)) {
        node.children.forEach(visit);
      }
    };
    visit(tree);
  };
};
