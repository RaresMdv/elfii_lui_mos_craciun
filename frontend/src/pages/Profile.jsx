import { useCallback, useEffect, useState } from 'react';
import { Navigate, useNavigate, useParams } from 'react-router-dom';
import { api } from '../api/client.js';
import Countdown from '../components/Countdown.jsx';
import Spinner from '../components/Spinner.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { useToast } from '../context/ToastContext.jsx';
import { ROLE_LABELS, STATUS_LABELS, formatDateTime, genderLabel, parseDate } from '../utils/format.js';

function PasswordForm() {
  const toast = useToast();
  const [form, setForm] = useState({ old: '', next: '', confirm: '' });
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  const submit = async (e) => {
    e.preventDefault();
    setError('');
    if (form.next.length < 6) return setError('Parola nouă trebuie să aibă cel puțin 6 caractere.');
    if (form.next !== form.confirm) return setError('Parolele noi nu coincid.');
    setBusy(true);
    try {
      await api.changePassword(form.old, form.next);
      toast.success('Parola a fost schimbată.');
      setForm({ old: '', next: '', confirm: '' });
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="form form--inline" onSubmit={submit}>
      <h3>Schimbă parola</h3>
      {error && <div className="notice notice--error" role="alert">{error}</div>}
      <label>
        Parola actuală
        <input type="password" value={form.old} onChange={set('old')} autoComplete="current-password" required />
      </label>
      <label>
        Parola nouă
        <input type="password" value={form.next} onChange={set('next')} autoComplete="new-password" required />
      </label>
      <label>
        Confirmă parola nouă
        <input type="password" value={form.confirm} onChange={set('confirm')} autoComplete="new-password" required />
      </label>
      <button className="btn btn--spruce" disabled={busy}>{busy ? 'Se salvează…' : 'Salvează parola'}</button>
    </form>
  );
}

function MyLetters() {
  const toast = useToast();
  const [letters, setLetters] = useState(null);
  const [error, setError] = useState('');
  const [confirmId, setConfirmId] = useState(null);
  const [cancelingId, setCancelingId] = useState(null);

  const load = useCallback(async () => {
    try {
      setLetters(await api.myLetters());
      setError('');
    } catch (e) {
      setError(e.message);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const cancel = async (letter) => {
    setCancelingId(letter.id);
    try {
      await api.cancelLetter(letter.id);
      toast.success(`Ai renunțat la scrisoarea lui ${letter.nume}. Este din nou disponibilă pe site.`);
      setConfirmId(null);
    } catch (e) {
      toast.error(e.message);
    } finally {
      setCancelingId(null);
      await load(); // reîncarcă oricum: starea poate fi schimbată între timp (expirare, recepționer)
    }
  };

  if (error) return <div className="notice notice--error" role="alert">{error}</div>;
  if (!letters) return <Spinner />;

  const active = letters.filter((l) => l.status === 'claimed');
  const done = letters.filter((l) => l.status === 'completed');

  return (
    <section className="card">
      <h2>Scrisorile mele</h2>
      <p className="muted">{active.length} din 3 rezervări active.</p>

      {letters.length === 0 && (
        <div className="empty empty--inline">
          <p>Nu ai nicio scrisoare rezervată. Alege una din lista de pe prima pagină.</p>
        </div>
      )}

      <ul className="my-letters">
        {active.map((l) => (
          <li key={l.id} className="my-letter">
            <div className="my-letter__top">
              <strong>{l.nume}</strong>
              <span className="badge badge--claimed">{STATUS_LABELS[l.status]}</span>
            </div>
            <p className="muted">
              #{l.id} · {genderLabel(l.gen)}, {l.varsta} ani
            </p>
            <p>{l.descriere}</p>
            <div className="my-letter__deadline">
              <span>
                Timp rămas: <Countdown expiresAt={l.expires_at} onExpire={load} />
              </span>
              <span className="muted">Expiră pe {formatDateTime(parseDate(l.expires_at))}</span>
            </div>
            {confirmId === l.id ? (
              <div className="my-letter__confirm" role="alertdialog" aria-label="Confirmă renunțarea">
                <p>Sigur renunți la scrisoarea lui {l.nume}? Ea va reapărea pe site pentru ceilalți elfi.</p>
                <div className="my-letter__confirm-actions">
                  <button type="button" className="btn btn--danger" disabled={cancelingId === l.id} onClick={() => cancel(l)}>
                    {cancelingId === l.id ? 'Se anulează…' : 'Da, renunț'}
                  </button>
                  <button type="button" className="btn btn--outline" disabled={cancelingId === l.id} onClick={() => setConfirmId(null)}>
                    Nu, o păstrez
                  </button>
                </div>
              </div>
            ) : (
              <button type="button" className="btn btn--danger-outline btn--small-block" onClick={() => setConfirmId(l.id)}>
                Renunță la scrisoare
              </button>
            )}
          </li>
        ))}
        {done.map((l) => (
          <li key={l.id} className="my-letter my-letter--done">
            <div className="my-letter__top">
              <strong>{l.nume}</strong>
              <span className="badge badge--completed">{STATUS_LABELS[l.status]}</span>
            </div>
            <p className="muted">
              #{l.id} · {genderLabel(l.gen)}, {l.varsta} ani
            </p>
            <p>{l.descriere}</p>
          </li>
        ))}
      </ul>
    </section>
  );
}

export default function Profile() {
  const { profileId } = useParams();
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  // Un utilizator își poate vedea doar propriul profil (backend-ul expune doar /auth/me).
  if (String(user.id) !== profileId) return <Navigate to={`/profile/${user.id}`} replace />;

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <div className="profile">
      <section className="card">
        <div className="profile__head">
          <div>
            <h1>{user.username}</h1>
            <span className={`badge badge--role-${user.role}`}>{ROLE_LABELS[user.role]}</span>
          </div>
          <button type="button" className="btn btn--outline" onClick={handleLogout}>Deconectare</button>
        </div>
        <dl className="details">
          <div><dt>Username</dt><dd>{user.username}</dd></div>
          <div><dt>Email</dt><dd>{user.mail}</dd></div>
          <div><dt>Rol</dt><dd>{ROLE_LABELS[user.role]}</dd></div>
        </dl>
        <PasswordForm />
      </section>

      {user.role === 'user' && <MyLetters />}
    </div>
  );
}
