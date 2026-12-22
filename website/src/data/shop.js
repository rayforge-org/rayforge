// Curated shop teaser entries rendered on the landing page. These are plain
// static links to the Bagisto shop at /shop (same origin). No runtime fetch;
// the landing page stays a fully static build.
export const shopEntries = [
  {
    id: 'supporter',
    title: 'Rayforge Supporter',
    description:
      'Back Rayforge with a monthly or yearly contribution and unlock supporter perks.',
    href: '/shop/subscriptions/supporter',
    cta: 'Become a supporter',
  },
  {
    id: 'addons',
    title: 'Add-ons and digital goods',
    description:
      'License keys, add-ons and digital downloads for your laser, CNC or knife cutter.',
    href: '/shop/',
    cta: 'Browse the shop',
  },
  {
    id: 'devices',
    title: 'Buy a machine',
    description:
      'See the laser cutters and engravers Rayforge supports, with direct links to trusted shops.',
    href: '/resources/devices',
    cta: 'Browse devices',
  },
];
