import { useState } from 'react';
import { Link, Navigate, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';

export default function Register() {
  const { user, register } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({ username: '', mail: '', telefon: '', parola: '', confirm: '' });
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to="/" replace />;

  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  const submit = async (e) => {
    e.preventDefault();
    setError('');
    if (form.parola.length < 6) return setError('Parola trebuie să aibă cel puțin 6 caractere.');
    if (form.parola !== form.confirm) return setError('Parolele nu coincid.');
    if (!/^\+?[0-9 ()-]{7,20}$/.test(form.telefon.trim())) return setError('Număr de telefon invalid.');

    setBusy(true);
    try {
      // `telefon` e trimis deja; backend-ul îl ignoră până primește câmpul în UserCreate.
      await register({
        username: form.username.trim(),
        mail: form.mail.trim(),
        telefon: form.telefon.trim(),
        parola: form.parola,
      });
      navigate('/', { replace: true });
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth">
      <form className="card form" onSubmit={submit}>
        <h1>Creează un cont de elf</h1>
        {error && <div className="notice notice--error" role="alert">{error}</div>}
        <label>
          Username (unic)
          <input value={form.username} onChange={set('username')} autoComplete="username" required minLength={3} autoFocus />
        </label>
        <label>
          Email
          <input type="email" value={form.mail} onChange={set('mail')} autoComplete="email" required />
        </label>
        <label>
          Număr de telefon
          <input type="tel" value={form.telefon} onChange={set('telefon')} autoComplete="tel" required />
        </label>
        <label>
          Parolă
          <input type="password" value={form.parola} onChange={set('parola')} autoComplete="new-password" required />
        </label>
        <label>
          Confirmă parola
          <input type="password" value={form.confirm} onChange={set('confirm')} autoComplete="new-password" required />
        </label>
        <button className="btn btn--holly" disabled={busy}>{busy ? 'Se creează…' : 'Creează cont'}</button>
        <p className="form__alt">
          Ai deja cont? <Link to="/login">Conectează-te</Link>
        </p>
      </form>
    </div>
  );
}
