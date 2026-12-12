import { useCallback, useEffect, useState } from 'react';
import { api } from '../api/client.js';
import Modal from '../components/Modal.jsx';
import Spinner from '../components/Spinner.jsx';
import { useToast } from '../context/ToastContext.jsx';
import { STATUS_LABELS, genderLabel } from '../utils/format.js';

const GENDERS = [
  { value: 'M', label: 'Băiat (M)' },
  { value: 'F', label: 'Fată (F)' },
];

/* ---------- Formulare (fiecare acțiune = un form în modal) ---------- */

function useSubmit(onDone) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const run = async (fn) => {
    setBusy(true);
    setError('');
    try {
      await fn();
      onDone();
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  };
  return { busy, error, run, setError };
}

function ModifyCredentialsForm({ onDone }) {
  const toast = useToast();
  const [username, setUsername] = useState('');
  const [role, setRole] = useState('receptioner');
  const { busy, error, run } = useSubmit(onDone);

  const submit = (e) => {
    e.preventDefault();
    run(async () => {
      // Backend-ul schimbă rolul după id, deci: 1) căutăm username-ul, 2) aplicăm schimbarea.
      const name = username.trim();
      const matches = await api.searchUsers(name);
      const target = matches.find((u) => u.username.toLowerCase() === name.toLowerCase());
      if (!target) throw new Error(`Nu există niciun utilizator cu username-ul „${name}”.`);
      if (target.role === 'superadmin') throw new Error('Rolul lui Moș Crăciun nu poate fi modificat.');
      const updated = await api.setUserRole(target.id, role);
      toast.success(`${updated.username} este acum ${role === 'user' ? 'Elf' : 'Recepționer'}.`);
    });
  };

  return (
    <form className="form" onSubmit={submit}>
      {error && <div className="notice notice--error" role="alert">{error}</div>}
      <label>
        Username exact
        <input value={username} onChange={(e) => setUsername(e.target.value)} required autoFocus />
      </label>
      <label>
        Rol nou
        <select value={role} onChange={(e) => setRole(e.target.value)}>
          <option value="user">Elf</option>
          <option value="receptioner">Recepționer</option>
        </select>
      </label>
      <button className="btn btn--holly" disabled={busy}>{busy ? 'Se aplică…' : 'Aplică'}</button>
    </form>
  );
}

function LetterFields({ values, setValues, required }) {
  const set = (k) => (e) => setValues((v) => ({ ...v, [k]: e.target.value }));
  return (
    <>
      <label>
        Nume copil
        <input value={values.nume} onChange={set('nume')} required={required} />
      </label>
      <div className="form__row">
        <label>
          Vârstă (1–17)
          <input type="number" min="1" max="17" value={values.varsta} onChange={set('varsta')} required={required} />
        </label>
        <label>
          Gen
          <select value={values.gen} onChange={set('gen')} required={required}>
            {!required && <option value="">— nemodificat —</option>}
            {GENDERS.map((g) => (
              <option key={g.value} value={g.value}>{g.label}</option>
            ))}
          </select>
        </label>
      </div>
      <label>
        Descriere (ce își dorește)
        <textarea rows={4} value={values.descriere} onChange={set('descriere')} required={required} />
      </label>
    </>
  );
}

function AddLetterForm({ onDone }) {
  const toast = useToast();
  const [values, setValues] = useState({ nume: '', varsta: '', gen: 'M', descriere: '' });
  const { busy, error, run } = useSubmit(onDone);

  const submit = (e) => {
    e.preventDefault();
    run(async () => {
      const created = await api.createLetter({
        nume: values.nume.trim(),
        varsta: Number(values.varsta),
        gen: values.gen,
        descriere: values.descriere.trim(),
      });
      toast.success(`Scrisoarea #${created.id} (${created.nume}) a fost adăugată.`);
    });
  };

  return (
    <form className="form" onSubmit={submit}>
      <p className="muted">ID-ul scrisorii este generat automat de baza de date.</p>
      {error && <div className="notice notice--error" role="alert">{error}</div>}
      <LetterFields values={values} setValues={setValues} required />
      <button className="btn btn--holly" disabled={busy}>{busy ? 'Se adaugă…' : 'Adaugă scrisoarea'}</button>
    </form>
  );
}

function ModifyLetterForm({ onDone, initialId = '' }) {
  const toast = useToast();
  const [id, setId] = useState(initialId);
  const [values, setValues] = useState({ nume: '', varsta: '', gen: '', descriere: '' });
  const [loaded, setLoaded] = useState(false);
  const { busy, error, run, setError } = useSubmit(onDone);

  const loadLetter = async () => {
    setError('');
    try {
      const l = await api.getLetter(Number(id));
      setValues({ nume: l.nume, varsta: String(l.varsta), gen: l.gen, descriere: l.descriere });
      setLoaded(true);
    } catch (e) {
      setLoaded(false);
      setError(e.message);
    }
  };

  const submit = (e) => {
    e.preventDefault();
    run(async () => {
      // Trimitem doar câmpurile completate (backend-ul ignoră valorile null).
      const payload = {};
      if (values.nume.trim()) payload.nume = values.nume.trim();
      if (values.varsta) payload.varsta = Number(values.varsta);
      if (values.gen) payload.gen = values.gen;
      if (values.descriere.trim()) payload.descriere = values.descriere.trim();
      const updated = await api.updateLetter(Number(id), payload);
      toast.success(`Scrisoarea #${updated.id} a fost actualizată.`);
    });
  };

  return (
    <form className="form" onSubmit={submit}>
      {error && <div className="notice notice--error" role="alert">{error}</div>}
      <div className="form__row form__row--end">
        <label>
          ID scrisoare
          <input type="number" min="1" value={id} onChange={(e) => { setId(e.target.value); setLoaded(false); }} required autoFocus={!initialId} />
        </label>
        <button type="button" className="btn btn--outline" onClick={loadLetter} disabled={!id}>
          Încarcă datele
        </button>
      </div>
      <p className="muted">
        {loaded ? 'Modifică doar ce vrei să schimbi.' : 'Încarcă scrisoarea ca să vezi valorile actuale, sau completează direct câmpurile de schimbat.'}
      </p>
      <LetterFields values={values} setValues={setValues} required={false} />
      <button className="btn btn--holly" disabled={busy || !id}>{busy ? 'Se salvează…' : 'Salvează modificările'}</button>
    </form>
  );
}

function EraseLetterForm({ onDone, initialId = '' }) {
  const toast = useToast();
  const [id, setId] = useState(initialId);
  const [letter, setLetter] = useState(null);
  const { busy, error, run, setError } = useSubmit(onDone);

  const lookup = async (e) => {
    e.preventDefault();
    setError('');
    try {
      setLetter(await api.getLetter(Number(id)));
    } catch (err) {
      setLetter(null);
      setError(err.message);
    }
  };

  const erase = () =>
    run(async () => {
      await api.deleteLetter(Number(id));
      toast.success(`Scrisoarea #${id} a fost ștearsă.`);
    });

  return (
    <div className="form">
      {error && <div className="notice notice--error" role="alert">{error}</div>}
      <form className="form__row form__row--end" onSubmit={lookup}>
        <label>
          ID scrisoare
          <input type="number" min="1" value={id} onChange={(e) => { setId(e.target.value); setLetter(null); }} required autoFocus={!initialId} />
        </label>
        <button className="btn btn--outline">Verifică</button>
      </form>
      {letter && (
        <div className="confirm">
          <p>
            Ștergi definitiv scrisoarea <strong>#{letter.id} · {letter.nume}</strong> ({letter.varsta} ani,{' '}
            {STATUS_LABELS[letter.status].toLowerCase()})?
            {letter.status !== 'unclaimed' && ' Un elf o are deja rezervată sau livrată.'}
          </p>
          <button type="button" className="btn btn--danger" disabled={busy} onClick={erase}>
            {busy ? 'Se șterge…' : 'Da, șterge scrisoarea'}
          </button>
        </div>
      )}
    </div>
  );
}

/* ---------- Pagina ---------- */

const ACTIONS = [
  { key: 'credentials', title: 'Modifică credențiale', desc: 'Fă un utilizator elf sau recepționer.', Form: ModifyCredentialsForm },
  { key: 'add', title: 'Adaugă scrisoare', desc: 'Pune o scrisoare nouă pe site.', Form: AddLetterForm },
  { key: 'modify', title: 'Modifică scrisoare', desc: 'Corectează nume, vârstă, gen sau descriere.', Form: ModifyLetterForm },
  { key: 'erase', title: 'Șterge scrisoare', desc: 'Elimină o scrisoare din baza de date.', Form: EraseLetterForm },
];

export default function Crud() {
  const toast = useToast();
  const [active, setActive] = useState(null); // { key, prefillId? }
  const [letters, setLetters] = useState(null);

  const loadLetters = useCallback(async () => {
    try {
      setLetters(await api.adminLetters());
    } catch (e) {
      toast.error(e.message);
    }
  }, [toast]);

  useEffect(() => {
    loadLetters();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const current = ACTIONS.find((a) => a.key === active?.key);
  const close = () => setActive(null);
  const done = () => {
    close();
    loadLetters();
  };

  return (
    <div className="crud">
      <h1>Administrare</h1>
      <div className="tiles">
        {ACTIONS.map((a) => (
          <button key={a.key} type="button" className="tile" onClick={() => setActive({ key: a.key })}>
            <span className="tile__title">{a.title}</span>
            <span className="tile__desc">{a.desc}</span>
          </button>
        ))}
      </div>

      <section className="card">
        <h2>Toate scrisorile</h2>
        {!letters ? (
          <Spinner />
        ) : letters.length === 0 ? (
          <p className="muted">Nu există scrisori încă. Adaugă prima scrisoare.</p>
        ) : (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>ID</th><th>Nume</th><th>Vârstă</th><th>Gen</th><th>Stare</th><th>Elf (id)</th><th />
                </tr>
              </thead>
              <tbody>
                {letters.map((l) => (
                  <tr key={l.id}>
                    <td>#{l.id}</td>
                    <td>{l.nume}</td>
                    <td>{l.varsta}</td>
                    <td>{genderLabel(l.gen)}</td>
                    <td><span className={`badge badge--${l.status}`}>{STATUS_LABELS[l.status]}</span></td>
                    <td>{l.user_id ?? '—'}</td>
                    <td className="table__actions">
                      <button type="button" className="link-btn" onClick={() => setActive({ key: 'modify', prefillId: String(l.id) })}>Modifică</button>
                      <button type="button" className="link-btn link-btn--danger" onClick={() => setActive({ key: 'erase', prefillId: String(l.id) })}>Șterge</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {current && (
        <Modal title={current.title} onClose={close}>
          <current.Form onDone={done} initialId={active.prefillId} />
        </Modal>
      )}
    </div>
  );
}
