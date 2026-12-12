import { useState } from 'react';
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';

export default function Login() {
  const { user, login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const from = location.state?.from || '/';

  const [form, setForm] = useState({ username: '', parola: '' });
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to={from} replace />;

  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  const submit = async (e) => {
    e.preventDefault();
    setError('');
    setBusy(true);
    try {
      const u = await login(form.username.trim(), form.parola);
      // Fiecare rol pornește de la pagina lui de lucru
      const home = u.role === 'receptionist' ? '/find-letter' : u.role === 'superadmin' ? '/crud' : from;
      navigate(home, { replace: true });
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth">
      <form className="card form" onSubmit={submit}>
        <h1>Conectare</h1>
        {error && <div className="notice notice--error" role="alert">{error}</div>}
        <label>
          Username
          <input value={form.username} onChange={set('username')} autoComplete="username" required autoFocus />
        </label>
        <label>
          Parolă
          <input type="password" value={form.parola} onChange={set('parola')} autoComplete="current-password" required />
        </label>
        <button className="btn btn--holly" disabled={busy}>{busy ? 'Se conectează…' : 'Conectează-te'}</button>
        <p className="form__alt">
          Nu ai cont? <Link to="/register">Creează unul</Link>
        </p>
      </form>
    </div>
  );
}
