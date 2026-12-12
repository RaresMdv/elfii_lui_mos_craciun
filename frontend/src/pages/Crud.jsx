import { useCallback, useEffect, useState } from 'react';
import { BASE_URL, api } from '../api/client.js';
import Modal from '../components/Modal.jsx';
import Spinner from '../components/Spinner.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { useToast } from '../context/ToastContext.jsx';
import { STATUS_LABELS, genderLabel } from '../utils/format.js';

const GENDERS = [
  { value: 'M', label: 'Băiat (M)' },
  { value: 'F', label: 'Fată (F)' },
];

const NEED_CATEGORIES = ['Haine', 'Încălțăminte', 'Jucării', 'Rechizite', 'Alimente', 'Altele'];

const ROLE_LABELS = {
  user: 'Elf',
  moderator: 'Moderator',
  receptioner: 'Recepționer',
};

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
  const [role, setRole] = useState('moderator');
  const { busy, error, run } = useSubmit(onDone);

  const submit = (e) => {
    e.preventDefault();
    run(async () => {
      const name = username.trim();
      const matches = await api.searchUsers(name);
      const target = matches.find((u) => u.username.toLowerCase() === name.toLowerCase());
      if (!target) throw new Error(`Nu există niciun utilizator cu username-ul „${name}”.`);
      if (target.role === 'superadmin') throw new Error('Rolul lui Moș Crăciun nu poate fi modificat.');
      const updated = await api.setUserRole(target.id, role);
      toast.success(`${updated.username} este acum ${ROLE_LABELS[role] || role}.`);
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
          <option value="moderator">Moderator</option>
          <option value="receptioner">Recepționer</option>
        </select>
      </label>
      <button className="btn btn--holly" disabled={busy}>{busy ? 'Se aplică…' : 'Aplică'}</button>
    </form>
  );
}

function LetterFields({ values, setValues, required }) {
  const toast = useToast();
  const [ocrBusy, setOcrBusy] = useState(false);
  const set = (k) => (e) => setValues((v) => ({ ...v, [k]: e.target.value }));

  const handleImageUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setOcrBusy(true);
    try {
      const res = await api.uploadLetterOcr(file);
      setValues((v) => ({
        ...v,
        image_url: res.image_url,
        descriere: res.text || v.descriere,
        nume: !v.nume && res.detected_name ? res.detected_name : v.nume,
        varsta: !v.varsta && res.detected_age ? String(res.detected_age) : v.varsta,
      }));
      if (res.text) {
        toast.success('Poza a fost încărcată și textul a fost extras în descriere.');
      } else if (res.ocr_error) {
        toast.error(`Poza s-a încărcat, dar OCR a eșuat: ${res.ocr_error}`);
      } else {
        toast.success('Poza a fost încărcată, dar nu s-a putut citi scrisul (completează manual).');
      }
    } catch (err) {
      toast.error(err.message);
    } finally {
      setOcrBusy(false);
    }
  };

  return (
    <>
      <label>
        Poză scrisoare (opțional — extrage automat textul prin OCR)
        <input type="file" accept="image/*" onChange={handleImageUpload} disabled={ocrBusy} />
      </label>
      {ocrBusy && <p className="muted">Se procesează imaginea prin OCR…</p>}
      {values.image_url && (
        <div style={{ marginBottom: '0.5rem' }}>
          <img
            src={`${BASE_URL}${values.image_url}`}
            alt="Previzualizare scrisoare"
            style={{ maxHeight: '140px', borderRadius: '8px', border: '1px solid #ddd' }}
          />
        </div>
      )}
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
  const [values, setValues] = useState({ nume: '', varsta: '', gen: 'M', descriere: '', image_url: '' });
  const { busy, error, run } = useSubmit(onDone);

  const submit = (e) => {
    e.preventDefault();
    run(async () => {
      const created = await api.createLetter({
        nume: values.nume.trim(),
        varsta: Number(values.varsta),
        gen: values.gen,
        descriere: values.descriere.trim(),
        image_url: values.image_url || null,
      });
      toast.success(`Scrisoarea #${created.id} (${created.nume}) a fost adăugată.`);
    });
  };

  return (
    <form className="form" onSubmit={submit}>
      <p className="muted">Încarcă o poză pentru completare automată OCR sau scrie datele manual.</p>
      {error && <div className="notice notice--error" role="alert">{error}</div>}
      <LetterFields values={values} setValues={setValues} required />
      <button className="btn btn--holly" disabled={busy}>{busy ? 'Se adaugă…' : 'Adaugă scrisoarea'}</button>
    </form>
  );
}

function ModifyLetterForm({ onDone, initialId = '' }) {
  const toast = useToast();
  const [id, setId] = useState(initialId);
  const [values, setValues] = useState({ nume: '', varsta: '', gen: '', descriere: '', image_url: '' });
  const [loaded, setLoaded] = useState(false);
  const { busy, error, run, setError } = useSubmit(onDone);

  const loadLetter = async () => {
    setError('');
    try {
      const l = await api.getLetter(Number(id));
      setValues({
        nume: l.nume,
        varsta: String(l.varsta),
        gen: l.gen,
        descriere: l.descriere,
        image_url: l.image_url || '',
      });
      setLoaded(true);
    } catch (e) {
      setLoaded(false);
      setError(e.message);
    }
  };

  const submit = (e) => {
    e.preventDefault();
    run(async () => {
      const payload = {};
      if (values.nume.trim()) payload.nume = values.nume.trim();
      if (values.varsta) payload.varsta = Number(values.varsta);
      if (values.gen) payload.gen = values.gen;
      if (values.descriere.trim()) payload.descriere = values.descriere.trim();
      if (values.image_url) payload.image_url = values.image_url;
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
        {loaded ? 'Modifică doar ce vrei să schimbi.' : 'Încarcă scrisoarea ca să vezi valorile actuale.'}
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
          </p>
          <button type="button" className="btn btn--danger" disabled={busy} onClick={erase}>
            {busy ? 'Se șterge…' : 'Da, șterge scrisoarea'}
          </button>
        </div>
      )}
    </div>
  );
}

function AddNeedForm({ onDone }) {
  const toast = useToast();
  const [titlu, setTitlu] = useState('');
  const [categorie, setCategorie] = useState('Haine');
  const [cantitate, setCantitate] = useState('1');
  const [letterId, setLetterId] = useState('');
  const [descriere, setDescriere] = useState('');
  const { busy, error, run } = useSubmit(onDone);

  const submit = (e) => {
    e.preventDefault();
    run(async () => {
      await api.createNeed({
        titlu: titlu.trim(),
        categorie,
        cantitate_necesara: Number(cantitate),
        letter_id: letterId ? Number(letterId) : null,
        descriere: descriere.trim(),
      });
      toast.success(`Necesitatea „${titlu.trim()}” a fost adăugată.`);
    });
  };

  return (
    <form className="form" onSubmit={submit}>
      {error && <div className="notice notice--error" role="alert">{error}</div>}
      <label>
        Titlu obiect necesar (ex. Ghete iarnă mărimea 36)
        <input value={titlu} onChange={(e) => setTitlu(e.target.value)} required autoFocus />
      </label>
      <div className="form__row">
        <label>
          Categorie
          <select value={categorie} onChange={(e) => setCategorie(e.target.value)}>
            {NEED_CATEGORIES.map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </label>
        <label>
          Cantitate necesară
          <input type="number" min="1" value={cantitate} onChange={(e) => setCantitate(e.target.value)} required />
        </label>
      </div>
      <label>
        ID Scrisoare asociată (opțional)
        <input type="number" min="1" placeholder="Lasă gol pentru necesitate generală" value={letterId} onChange={(e) => setLetterId(e.target.value)} />
      </label>
      <label>
        Detalii suplimentare
        <textarea rows={3} value={descriere} onChange={(e) => setDescriere(e.target.value)} />
      </label>
      <button className="btn btn--holly" disabled={busy}>{busy ? 'Se adaugă…' : 'Adaugă necesitate'}</button>
    </form>
  );
}

const ALL_ACTIONS = [
  { key: 'credentials', title: 'Modifică credențiale', desc: 'Fă un utilizator elf, moderator sau recepționer.', Form: ModifyCredentialsForm, superadminOnly: true },
  { key: 'add', title: 'Adaugă scrisoare', desc: 'Încarcă o poză OCR sau adaugă manual o scrisoare.', Form: AddLetterForm },
  { key: 'modify', title: 'Modifică scrisoare', desc: 'Corectează nume, vârstă, gen sau descriere.', Form: ModifyLetterForm },
  { key: 'erase', title: 'Șterge scrisoare', desc: 'Elimină o scrisoare din baza de date.', Form: EraseLetterForm },
  { key: 'add-need', title: 'Adaugă necesitate', desc: 'Publică un obiect necesar pentru donații.', Form: AddNeedForm },
];

export default function Crud() {
  const { user } = useAuth();
  const toast = useToast();
  const [active, setActive] = useState(null);
  const [letters, setLetters] = useState(null);
  const [needs, setNeeds] = useState(null);

  const actions = ALL_ACTIONS.filter((a) => !a.superadminOnly || user?.role === 'superadmin');

  const loadAll = useCallback(async () => {
    try {
      const [lettersData, needsData] = await Promise.all([api.adminLetters(), api.listNeeds()]);
      setLetters(lettersData);
      setNeeds(needsData);
    } catch (e) {
      toast.error(e.message);
    }
  }, [toast]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const handleDeleteNeed = async (id, titlu) => {
    if (!window.confirm(`Ștergi necesitatea „${titlu}”?`)) return;
    try {
      await api.deleteNeed(id);
      toast.success('Necesitatea a fost ștearsă.');
      loadAll();
    } catch (e) {
      toast.error(e.message);
    }
  };

  const current = actions.find((a) => a.key === active?.key);
  const close = () => setActive(null);
  const done = () => {
    close();
    loadAll();
  };

  return (
    <div className="crud">
      <h1>Administrare</h1>
      <div className="tiles">
        {actions.map((a) => (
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
                  <th>ID</th><th>Nume</th><th>Vârstă</th><th>Gen</th><th>Stare</th><th>Poză</th><th />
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
                    <td>{l.image_url ? <a href={`${BASE_URL}${l.image_url}`} target="_blank" rel="noreferrer">Vezi</a> : '—'}</td>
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

      <section className="card" style={{ marginTop: '1.5rem' }}>
        <h2>Obiecte necesare & Donații</h2>
        {!needs ? (
          <Spinner />
        ) : needs.length === 0 ? (
          <p className="muted">Nu există necesități publicate încă.</p>
        ) : (
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Titlu</th><th>Categorie</th><th>Progres</th><th>Copil</th><th />
                </tr>
              </thead>
              <tbody>
                {needs.map((n) => (
                  <tr key={n.id}>
                    <td>{n.titlu}</td>
                    <td>{n.categorie}</td>
                    <td>{n.cantitate_donata} / {n.cantitate_necesara}</td>
                    <td>{n.letter_nume ? `#${n.letter_id} ${n.letter_nume}` : 'General'}</td>
                    <td className="table__actions">
                      <button type="button" className="link-btn link-btn--danger" onClick={() => handleDeleteNeed(n.id, n.titlu)}>Șterge</button>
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