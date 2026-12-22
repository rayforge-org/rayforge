import React from 'react';
import SupportAfterDownload from '@site/src/components/SupportAfterDownload';

// Docusaurus theme Root: wraps every page. We mount the post-download Patreon
// pitch here so it works on the landing page, installation docs and anywhere
// else a direct download link appears.
export default function Root({ children }) {
  return (
    <>
      {children}
      <SupportAfterDownload />
    </>
  );
}
