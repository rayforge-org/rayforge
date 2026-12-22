import React from 'react';
import { translate } from '@docusaurus/Translate';
import Link from '@docusaurus/Link';

export default function AffiliateDisclosure() {
  return (
    <p className="rfAffiliateDisclosure">
      {translate({
        id: 'affiliate.disclosure.text',
        message:
          'Some links on this page are affiliate links. If you buy through them, we may earn a small commission at no extra cost to you. This does not influence our recommendations.',
      })}{' '}
      <Link to="/affiliate-disclosure">
        {translate({ id: 'affiliate.disclosure.more', message: 'Learn more' })}
      </Link>
    </p>
  );
}
