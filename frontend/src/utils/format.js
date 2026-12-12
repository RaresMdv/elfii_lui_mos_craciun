export const ROLE_LABELS = {
  user: 'Elf',
  moderator: 'Moderator',
  receptioner: 'Recepționer',
  superadmin: 'Moș Crăciun',
};

export const STATUS_LABELS = {
  unclaimed: 'Disponibilă',
  claimed: 'Rezervată',
  completed: 'Livrată',
};

export function genderLabel(gen) {
  const g = String(gen || '').trim().toLowerCase();
  if (['m', 'b', 'baiat', 'băiat', 'male'].includes(g)) return 'Băiat';
  if (['f', 'fata', 'fată', 'female'].includes(g)) return 'Fată';
  return gen || '—';
}

/**
 * Backend-ul poate trimite datetime fără fus orar (coloană TIMESTAMP).
 * Dacă lipsește offset-ul, îl tratăm ca UTC, ca să nu depindem de ora browserului.
 */
export function parseDate(value) {
  if (!value) return null;
  const hasZone = /([zZ]|[+-]\d{2}:?\d{2})$/.test(value);
  const d = new Date(hasZone ? value : `${value}Z`);
  return Number.isNaN(d.getTime()) ? null : d;
}

export function formatDateTime(value) {
  const d = value instanceof Date ? value : parseDate(value);
  if (!d) return '—';
  return d.toLocaleString('ro-RO', {
    day: '2-digit',
    month: 'long',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
  });
}

export function formatRemaining(ms) {
  if (ms <= 0) return 'Expirat';
  const total = Math.floor(ms / 1000);
  const days = Math.floor(total / 86400);
  const h = String(Math.floor((total % 86400) / 3600)).padStart(2, '0');
  const m = String(Math.floor((total % 3600) / 60)).padStart(2, '0');
  const s = String(total % 60).padStart(2, '0');
  return `${days > 0 ? `${days}z ` : ''}${h}:${m}:${s}`;
}

export function formatEventDate(value) {
  const d = parseDate(value);
  if (!d) return '—';
  return d.toLocaleString('ro-RO', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

const capitalize = (t) => (t ? t.charAt(0).toUpperCase() + t.slice(1) : t);

export const EVENT_STATUS_LABELS = {
  upcoming: 'Urmează',
  ongoing: 'În desfășurare',
  past: 'Încheiat',
};

/** Interval complet: „sâmbătă, 20 decembrie 2026, 10:00 – 14:00” sau cu ambele date dacă diferă ziua. */
export function formatEventRange(start, end) {
  const s = parseDate(start);
  if (!s) return '—';
  const startText = capitalize(formatEventDate(start));
  const e = parseDate(end);
  if (!e) return startText;
  const sameDay = s.toDateString() === e.toDateString();
  const endText = sameDay
    ? e.toLocaleTimeString('ro-RO', { hour: '2-digit', minute: '2-digit' })
    : formatEventDate(end);
  return `${startText} – ${endText}`;
}

/** ISO din backend -> valoare pentru <input type="datetime-local"> (ora locală a browserului). */
export function toDatetimeLocal(value) {
  const d = parseDate(value);
  if (!d) return '';
  const pad = (n) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
}
