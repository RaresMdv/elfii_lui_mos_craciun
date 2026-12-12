import { useEffect, useRef, useState } from 'react';
import { formatRemaining, parseDate } from '../utils/format.js';

/** Numărătoare inversă live până la `expiresAt`. Apelează `onExpire` o singură dată. */
export default function Countdown({ expiresAt, onExpire }) {
  const target = parseDate(expiresAt)?.getTime();
  const [now, setNow] = useState(Date.now());
  const fired = useRef(false);

  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(id);
  }, []);

  const remaining = target ? target - now : 0;

  useEffect(() => {
    if (target && remaining <= 0 && !fired.current) {
      fired.current = true;
      onExpire?.();
    }
  }, [remaining, target, onExpire]);

  if (!target) return <span className="countdown">—</span>;
  const urgent = remaining < 6 * 3600 * 1000;
  return (
    <span className={`countdown ${urgent ? 'countdown--urgent' : ''}`}>{formatRemaining(remaining)}</span>
  );
}
