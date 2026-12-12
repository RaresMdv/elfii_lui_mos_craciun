import { useState } from 'react';
import { api } from '../api/client.js';
import { useToast } from '../context/ToastContext.jsx';
import Countdown from '../components/Countdown.jsx';
import { STATUS_LABELS, formatDateTime, genderLabel, parseDate } from '../utils/format.js';

export default function FindLetter() {
  const toast = useToast();
  const [id, setId] = useState('');
  const [result, setResult] = useState(null); // { letter, order }
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [acting, setActing] = useState('');

  const fetchLetter = async (letterId) => {
    // Două apeluri existente: detaliile scrisorii + lista comenzilor (conține username-ul elfului).
    const [letter, orders] = await Promise.all([api.getLetter(letterId), api.receptionOrders()]);
    const order = orders.find((o) => o.id === letter.id) || null;
    return { letter, order };
  };

  const search = async (e) => {
    e.preventDefault();
    setError('');
    setResult(null);
    setBusy(true);
    try {
      setResult(await fetchLetter(Number(id)));
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const act = async (action, successMsg) => {
    setActing(action);
    try {
      await api.receptionAction(result.letter.id, action);
      toast.success(successMsg);
      setResult(await fetchLetter(result.letter.id));
    } catch (err) {
      toast.error(err.message);
    } finally {
      setActing('');
    }
  };

  const l = result?.letter;
  const o = result?.order;
  const claimed = l?.status === 'claimed';

  return (
    <div className="find">
      <h1>Caută scrisoare</h1>
      <form className="card find__bar" onSubmit={search}>
        <label>
          ID exact al scrisorii
          <input type="number" min="1" value={id} onChange={(e) => setId(e.target.value)} required autoFocus />
        </label>
        <button className="btn btn--holly" disabled={busy}>{busy ? 'Se caută…' : 'Caută'}</button>
      </form>

      {error && <div className="notice notice--error" role="alert">{error}</div>}

      {l && (
        <section className="card letter-detail">
          <div className="letter-detail__head">
            <h2>#{l.id} · {l.nume}</h2>
            <span className={`badge badge--${l.status}`}>{STATUS_LABELS[l.status]}</span>
          </div>
          <dl className="details">
            <div><dt>Vârstă</dt><dd>{l.varsta} ani</dd></div>
            <div><dt>Gen</dt><dd>{genderLabel(l.gen)}</dd></div>
          </dl>
          <p className="letter-detail__wish">{l.descriere}</p>

          <h3>Elful care a rezervat-o</h3>
          {l.user_id ? (
            <dl className="details">
              <div><dt>Username</dt><dd>{o?.username ?? '— (nu este în lista de comenzi active)'}</dd></div>
              <div><dt>ID utilizator</dt><dd>{l.user_id}</dd></div>
              <div><dt>Rezervată la</dt><dd>{formatDateTime(l.claimed_at)}</dd></div>
              {claimed && (
                <>
                  <div><dt>Expiră la</dt><dd>{formatDateTime(parseDate(l.expires_at))}</dd></div>
                  <div><dt>Timp rămas</dt><dd><Countdown expiresAt={l.expires_at} onExpire={() => fetchLetter(l.id).then(setResult).catch(() => {})} /></dd></div>
                </>
              )}
            </dl>
          ) : (
            <p className="muted">Nicio rezervare: scrisoarea este disponibilă pe site.</p>
          )}

          {claimed && (
            <div className="letter-detail__actions">
              <button className="btn btn--spruce" disabled={Boolean(acting)} onClick={() => act('accepted', `Scrisoarea #${l.id} a fost marcată ca livrată.`)}>
                {acting === 'accepted' ? 'Se salvează…' : 'Marchează ca livrată'}
              </button>
              <button className="btn btn--outline" disabled={Boolean(acting)} onClick={() => act('extend', 'Termenul a fost extins cu 24 de ore.')}>
                {acting === 'extend' ? 'Se extinde…' : 'Extinde cu 24 de ore'}
              </button>
              <button className="btn btn--danger-outline" disabled={Boolean(acting)} onClick={() => act('canceled', `Rezervarea scrisorii #${l.id} a fost anulată.`)}>
                {acting === 'canceled' ? 'Se anulează…' : 'Anulează rezervarea'}
              </button>
            </div>
          )}
        </section>
      )}
    </div>
  );
}
