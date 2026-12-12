import { CONTACT } from '../config/contact.js';

const stroke = { fill: 'none', stroke: 'currentColor', strokeWidth: 2, strokeLinecap: 'round', strokeLinejoin: 'round' };

function PhoneIcon() {
  return (
    <svg viewBox="0 0 24 24" width="18" height="18" {...stroke} aria-hidden="true">
      <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z" />
    </svg>
  );
}

function FacebookIcon() {
  return (
    <svg viewBox="0 0 24 24" width="20" height="20" {...stroke} aria-hidden="true">
      <path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z" />
    </svg>
  );
}

function InstagramIcon() {
  return (
    <svg viewBox="0 0 24 24" width="20" height="20" {...stroke} aria-hidden="true">
      <rect x="2" y="2" width="20" height="20" rx="5" ry="5" />
      <path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z" />
      <line x1="17.5" y1="6.5" x2="17.51" y2="6.5" />
    </svg>
  );
}

export default function Footer() {
  const phoneHref = `tel:${CONTACT.phone.replace(/[^\d+]/g, '')}`;

  return (
    <footer className="footer">
      <div className="footer__inner">
        <div className="footer__col">
          <strong className="footer__brand">{CONTACT.orgName}</strong>
          <p className="footer__tagline">{CONTACT.tagline}</p>
        </div>

        <div className="footer__col">
          <h2 className="footer__title">Contact</h2>
          <a className="footer__phone" href={phoneHref}>
            <PhoneIcon />
            <span>{CONTACT.phone}</span>
          </a>
        </div>

        <div className="footer__col">
          <h2 className="footer__title">Urmărește-ne</h2>
          <div className="footer__social">
            <a href={CONTACT.facebookUrl} target="_blank" rel="noopener noreferrer" aria-label="Pagina de Facebook (se deschide într-o filă nouă)" title="Facebook">
              <FacebookIcon />
            </a>
            <a href={CONTACT.instagramUrl} target="_blank" rel="noopener noreferrer" aria-label="Pagina de Instagram (se deschide într-o filă nouă)" title="Instagram">
              <InstagramIcon />
            </a>
          </div>
        </div>
      </div>
      <div className="footer__bottom">© {new Date().getFullYear()} {CONTACT.orgName}. Toate drepturile rezervate.</div>
    </footer>
  );
}
