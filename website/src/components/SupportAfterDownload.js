import React, { useEffect, useState } from 'react';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import { translate } from '@docusaurus/Translate';

const STORAGE_KEY = 'rf-patreon-pitch-dismissed';
const PATREON_URL = 'https://www.patreon.com/c/knipknap';

function isDownloadLink(anchor) {
  if (!anchor || !anchor.href) {
    return false;
  }
  return (
    anchor.hasAttribute('download') ||
    /github\.com\/.*\/releases\/(download|latest)/i.test(anchor.href) ||
    /\.(AppImage|exe|dmg|deb|zip|tar\.gz|msix)(\?|$)/i.test(anchor.href)
  );
}

/**
 * Listens for clicks on download links anywhere on the page and shows a small,
 * non-blocking Patreon support card after the download starts. The card is
 * dismissible and stays dismissed (localStorage). It never blocks the download.
 */
export default function SupportAfterDownload() {
  const { siteConfig } = useDocusaurusContext();
  const [visible, setVisible] = useState(false);
  const [dismissed, setDismissed] = useState(false);

  useEffect(() => {
    if (typeof window === 'undefined') {
      return undefined;
    }
    try {
      if (window.localStorage.getItem(STORAGE_KEY) === '1') {
        setDismissed(true);
      }
    } catch {
      // localStorage can be disabled; still show the card once per page load.
    }

    function onClick(event) {
      const anchor = event.target && event.target.closest ? event.target.closest('a') : null;
      if (!isDownloadLink(anchor)) {
        return;
      }
      if (typeof window !== 'undefined' && window.umami && typeof window.umami.track === 'function') {
        window.umami.track('support_pitch_shown', { page: window.location.pathname });
      }
      setVisible(true);
    }

    document.addEventListener('click', onClick, true);
    return () => document.removeEventListener('click', onClick, true);
  }, []);

  if (dismissed) {
    return null;
  }

  function dismiss() {
    setVisible(false);
    setDismissed(true);
    try {
      window.localStorage.setItem(STORAGE_KEY, '1');
    } catch {
      // ignore
    }
  }

  if (!visible) {
    return null;
  }

  return (
    <div
      className="rfSupportPitch"
      role="region"
      aria-label={translate({ id: 'support.pitch.aria', message: 'Support Rayforge' })}
    >
      <div className="rfSupportPitchBody">
        <strong>
          {translate({ id: 'support.pitch.title', message: 'Enjoying Rayforge?' })}
        </strong>
        <span>
          {translate({
            id: 'support.pitch.text',
            message:
              'It is free and open source. If it saves you time, consider supporting development on Patreon.',
          })}
        </span>
        <a
          href={PATREON_URL}
          target="_blank"
          rel="noopener noreferrer"
          onClick={() => {
            if (typeof window !== 'undefined' && window.umami && typeof window.umami.track === 'function') {
              window.umami.track('support_pitch_click', { page: window.location.pathname });
            }
          }}
        >
          {translate({ id: 'support.pitch.button', message: 'Support on Patreon' })}
        </a>
      </div>
      <button
        type="button"
        className="rfSupportPitchClose"
        aria-label={translate({ id: 'support.pitch.dismiss', message: 'Dismiss' })}
        onClick={dismiss}
      >
        ×
      </button>
    </div>
  );
}
