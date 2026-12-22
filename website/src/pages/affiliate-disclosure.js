import React from 'react';
import Layout from '@theme/Layout';
import Link from '@docusaurus/Link';

export default function AffiliateDisclosurePage() {
  return (
    <Layout
      title="Affiliate Disclosure"
      description="How affiliate links work on rayforge.org."
    >
      <main className="container margin-vert--lg" style={{ maxWidth: '48rem' }}>
        <h1>Affiliate Disclosure</h1>
        <p>
          Some product links on rayforge.org — especially on the{' '}
          <Link to="/resources/devices">Devices</Link> page and in blog posts —
          are affiliate links. If you buy a machine or product through one of
          these links, we may receive a small commission from the seller. The
          price you pay is the same.
        </p>
        <p>
          Affiliate commissions help fund the ongoing development of Rayforge
          and keep it free and open source. They do not influence which devices
          we recommend or how we describe them.
        </p>
        <p>
          Affiliate links on this site are marked with{' '}
          <code>rel=&quot;sponsored nofollow&quot;</code> in the page HTML and
          are never hidden inside content as undisclosed paid placements.
        </p>
        <p>
          If you have a question about a specific link, contact{' '}
          <a href="mailto:sam@barebaric.com">sam@barebaric.com</a>.
        </p>
      </main>
    </Layout>
  );
}
