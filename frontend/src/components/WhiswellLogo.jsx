import { useEffect, useState } from 'react';

export function detectThemeVariant() {
  if (typeof document === 'undefined') return 'basic';
  const root = document.documentElement;
  const body = document.body;

  const cssMode = getComputedStyle(root).getPropertyValue('--theme-mode').trim().toLowerCase();
  if (cssMode === 'festive' || cssMode === 'christmas') return 'festive';
  if (cssMode === 'basic' || cssMode === 'midnight') return 'basic';

  const combined = `${root.getAttribute('data-theme') || ''} ${body?.getAttribute('data-theme') || ''} ${root.className} ${body?.className || ''}`.toLowerCase();

  if (
    ['christmas', 'craciun', 'festive', 'santa', 'mos', 'elf', 'xmas', 'winter', 'holly', 'red', 'green'].some(
      (k) => combined.includes(k)
    )
  ) {
    return 'festive';
  }

  return 'basic';
}

export function useBrandTheme() {
  const [themeVariant, setThemeVariant] = useState(detectThemeVariant);

  useEffect(() => {
    const update = () => setThemeVariant(detectThemeVariant());
    update();

    const observer = new MutationObserver(update);
    observer.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['data-theme', 'class', 'style'],
    });
    if (document.body) {
      observer.observe(document.body, {
        attributes: true,
        attributeFilter: ['data-theme', 'class', 'style'],
      });
    }
    return () => observer.disconnect();
  }, []);

  const isBasic = themeVariant === 'basic';

  useEffect(() => {
    document.title = isBasic
      ? 'Whiswell — Fântâna dorințelor'
      : 'Whiswell · Elfii lui Moș Crăciun';
  }, [isBasic]);

  return {
    themeVariant,
    isBasic,
    brandTitle: isBasic ? 'Whiswell' : 'Elfii lui Moș Crăciun',
    brandSubtitle: isBasic ? null : 'Whiswell',
    roles: isBasic
      ? {
          superadmin: 'Administrator',
          user: 'Voluntar',
          receptionist: 'Recepționer',
        }
      : {
          superadmin: 'Moș Crăciun',
          user: 'Elf',
          receptionist: 'Receptionist',
        },
    credentialsDescription: isBasic
      ? 'Fă un utilizator voluntar sau recepționer.'
      : 'Fă un utilizator elf sau receptionist.',
    ocrSubtitle: isBasic
      ? 'Extragem textul și îl structurăm automat în formular'
      : 'Extragem textul și îl corectăm automat pentru elfi',
  };
}

export default function WhiswellLogo({
  size = 40,
  showText = true,
  animated = false,
  className = '',
}) {
  const { isBasic, brandTitle, brandSubtitle } = useBrandTheme();

  const palette = isBasic
    ? {
        bg: '#0c162b',
        ring: '#7dd3fc',
        well: '#f8fafc',
        giftPrimary: '#38bdf8',
        giftSecondary: '#7dd3fc',
        ribbon: '#08101e',
        ribbonAlt: '#08101e',
        sparkle: '#7dd3fc',
      }
    : {
        bg: '#0a2e22',
        ring: '#d4af37',
        well: '#d4af37',
        giftPrimary: '#e05a47',
        giftSecondary: '#faf7f2',
        ribbon: '#faf7f2',
        ribbonAlt: '#e05a47',
        sparkle: '#f3d266',
      };

  return (
    <span
      className={`whiswell-brand ${animated ? 'whiswell-brand--animated' : ''} ${className}`}
      style={{ display: 'inline-flex', alignItems: 'center', gap: '0.75rem' }}
    >
      <svg
        width={size}
        height={size}
        viewBox="0 0 120 120"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
        className="whiswell-emblem"
        style={{ flexShrink: 0, overflow: 'visible' }}
      >
        <circle cx="60" cy="60" r="56" fill={palette.bg} />
        <circle cx="60" cy="60" r="51" stroke={palette.ring} strokeWidth="2.4" />
        <circle
          cx="60"
          cy="60"
          r="46"
          stroke={palette.ring}
          strokeWidth="1"
          strokeDasharray="3 4"
        />

        <g className={animated ? 'whiswell-sparkles' : ''}>
          <path
            d="M60 17L61.8 22.2L67 24L61.8 25.8L60 31L58.2 25.8L53 24L58.2 22.2L60 17Z"
            fill={palette.sparkle}
          />
          <circle cx="48" cy="23" r="1.6" fill={palette.sparkle} />
          <circle cx="72" cy="22" r="1.6" fill={palette.sparkle} />
          <circle cx="51" cy="30" r="1.2" fill={palette.sparkle} />
        </g>

        {animated && (
          <g className="whiswell-jumping-gifts">
            <g className="whiswell-jump-gift whiswell-jump-gift--1">
              <rect x="51" y="54" width="14" height="12" rx="2" fill={palette.giftPrimary} />
              <rect x="57" y="54" width="2.4" height="12" fill={palette.ribbon} />
              <rect x="51" y="59" width="14" height="2.4" fill={palette.ribbon} />
            </g>
            <g className="whiswell-jump-gift whiswell-jump-gift--2">
              <rect x="53" y="52" width="15" height="13" rx="2" fill={palette.giftSecondary} />
              <rect x="59.3" y="52" width="2.4" height="13" fill={palette.ribbonAlt} />
              <rect x="53" y="57.3" width="15" height="2.4" fill={palette.ribbonAlt} />
            </g>
            <g className="whiswell-jump-gift whiswell-jump-gift--3">
              <rect x="55" y="54" width="13" height="11" rx="2" fill={palette.giftPrimary} />
              <rect x="60.3" y="54" width="2.2" height="11" fill={palette.ribbon} />
              <rect x="55" y="58.4" width="13" height="2.2" fill={palette.ribbon} />
            </g>
          </g>
        )}

        <polygon
          points="36,48 60,33 84,48"
          fill={palette.well}
          stroke={palette.bg}
          strokeWidth="1.5"
          strokeLinejoin="round"
        />
        <line x1="43" y1="43.5" x2="77" y2="43.5" stroke={palette.bg} strokeWidth="1.4" />

        <rect x="43" y="48" width="3.5" height="21" fill={palette.well} />
        <rect x="73.5" y="48" width="3.5" height="21" fill={palette.well} />
        <line
          x1="41"
          y1="55"
          x2="82"
          y2="55"
          stroke={palette.well}
          strokeWidth="2.4"
          strokeLinecap="round"
        />
        <path
          d="M82 55V59H85"
          stroke={palette.well}
          strokeWidth="2.2"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <line x1="60" y1="55" x2="60" y2="60" stroke={palette.well} strokeWidth="1.8" />
        <polygon points="56,60 64,60 62.8,67 57.2,67" fill={palette.well} />

        <rect x="41" y="69" width="38" height="22" rx="3" fill={palette.well} />
        <line x1="41" y1="76" x2="79" y2="76" stroke={palette.bg} strokeWidth="1.5" />
        <line x1="41" y1="83.5" x2="79" y2="83.5" stroke={palette.bg} strokeWidth="1.5" />
        <line x1="53" y1="69" x2="53" y2="76" stroke={palette.bg} strokeWidth="1.5" />
        <line x1="67" y1="69" x2="67" y2="76" stroke={palette.bg} strokeWidth="1.5" />
        <line x1="60" y1="76" x2="60" y2="83.5" stroke={palette.bg} strokeWidth="1.5" />

        <g className={animated ? 'whiswell-base-gift whiswell-base-gift--1' : ''}>
          <rect x="27" y="77" width="14" height="14" rx="2" fill={palette.giftSecondary} />
          <rect x="33" y="77" width="2.2" height="14" fill={palette.ribbonAlt} />
          <rect x="27" y="83" width="14" height="2.2" fill={palette.ribbonAlt} />
        </g>

        <g className={animated ? 'whiswell-base-gift whiswell-base-gift--2' : ''}>
          <rect x="35" y="82" width="16" height="14" rx="2" fill={palette.giftPrimary} />
          <rect x="42" y="82" width="2.4" height="14" fill={palette.ribbon} />
          <rect x="35" y="88" width="16" height="2.4" fill={palette.ribbon} />
          <path
            d="M43 82C40.5 78.5 37.5 80 41 82M43 82C45.5 78.5 48.5 80 45 82"
            stroke={palette.ribbon}
            strokeWidth="1.6"
            strokeLinecap="round"
          />
        </g>

        <g className={animated ? 'whiswell-base-gift whiswell-base-gift--3' : ''}>
          <rect x="79" y="77" width="14" height="14" rx="2" fill={palette.giftSecondary} />
          <rect x="85" y="77" width="2.2" height="14" fill={palette.ribbonAlt} />
          <rect x="79" y="83" width="14" height="2.2" fill={palette.ribbonAlt} />
        </g>

        <g className={animated ? 'whiswell-base-gift whiswell-base-gift--4' : ''}>
          <rect x="69" y="82" width="16" height="14" rx="2" fill={palette.giftPrimary} />
          <rect x="76" y="82" width="2.4" height="14" fill={palette.ribbon} />
          <rect x="69" y="88" width="16" height="2.4" fill={palette.ribbon} />
          <path
            d="M77 82C74.5 78.5 71.5 80 75 82M77 82C79.5 78.5 82.5 80 79 82"
            stroke={palette.ribbon}
            strokeWidth="1.6"
            strokeLinecap="round"
          />
        </g>
      </svg>

      {showText && (
        <span style={{ display: 'flex', flexDirection: 'column', lineHeight: 1.15 }}>
          <span
            className="whiswell-wordmark"
            style={{
              fontWeight: 800,
              fontSize: '1.22rem',
              letterSpacing: '-0.02em',
            }}
          >
            {brandTitle}
          </span>
          {brandSubtitle && (
            <span
              style={{
                fontSize: '0.74rem',
                fontWeight: 600,
                opacity: 0.78,
              }}
            >
              {brandSubtitle}
            </span>
          )}
        </span>
      )}
    </span>
  );
}