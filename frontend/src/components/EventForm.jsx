import { useState } from 'react';
import { api } from '../api/client.js';
import { useToast } from '../context/ToastContext.jsx';
import { toDatetimeLocal } from '../utils/format.js';
import Modal from './Modal.jsx';

const EMPTY = { title: '', descriere: '', locatie: '', data: '', data_sfarsit: '', image_url: '' };

function fromEvent(event) {
  if (!event) return EMPTY;
  return {
    title: event.title,
    descriere: event.descriere,
    locatie: event.locatie,
    data: toDatetimeLocal(event.data),
    data_sfarsit: toDatetimeLocal(event.data_sfarsit),
    image_url: event.image_url || '',
  };
}

/** Formular de creare / editare eveniment (doar pentru administratori și moderatori). */
export default function EventForm({ event, onSaved, onClose }) {
  const toast = useToast();
  const [values, setValues] = useState(() => fromEvent(event));
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setValues((v) => ({ ...v, [k]: e.target.value }));

  const submit = async (e) => {
    e.preventDefault();
    setError('');

    const start = new Date(values.data);
    if (Number.isNaN(start.getTime())) return setError('Alege o dată și o oră de început valide.');
    let end = null;
    if (values.data_sfarsit) {
      end = new Date(values.data_sfarsit);
      if (Number.isNaN(end.getTime())) return setError('Data de sfârșit nu este validă.');
      if (end < start) return setError('Data de sfârșit nu poate fi înaintea datei de început.');
    }
    const imageUrl = values.image_url.trim();
    if (imageUrl && !/^https?:\/\//i.test(imageUrl)) {
      return setError('Linkul imaginii trebuie să înceapă cu http:// sau https://');
    }

    // toISOString include fusul orar, deci nu depindem de setările serverului
    const payload = {
      title: values.title.trim(),
      descriere: values.descriere.trim(),
      locatie: values.locatie.trim(),
      data: start.toISOString(),
      data_sfarsit: end ? end.toISOString() : null,
      image_url: imageUrl || null,
    };

    setBusy(true);
    try {
      const saved = event ? await api.updateEvent(event.id, payload) : await api.createEvent(payload);
      toast.success(event ? 'Evenimentul a fost actualizat.' : 'Evenimentul a fost creat.');
      onSaved(saved);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <Modal title={event ? 'Editează evenimentul' : 'Eveniment nou'} onClose={onClose}>
      <form className="form" onSubmit={submit}>
        {error && <div className="notice notice--error" role="alert">{error}</div>}
        <label>
          Titlu
          <input value={values.title} onChange={set('title')} maxLength={150} required autoFocus />
        </label>
        <label>
          Locație
          <input value={values.locatie} onChange={set('locatie')} maxLength={200} required />
        </label>
        <div className="form__row">
          <label>
            Începe la
            <input type="datetime-local" value={values.data} onChange={set('data')} required />
          </label>
          <label>
            Se termină la <span className="muted">(opțional)</span>
            <input
              type="datetime-local"
              value={values.data_sfarsit}
              min={values.data || undefined}
              onChange={set('data_sfarsit')}
            />
          </label>
        </div>
        <label>
          Imagine <span className="muted">(link opțional)</span>
          <input
            type="url"
            value={values.image_url}
            onChange={set('image_url')}
            maxLength={1000}
            placeholder="https://…"
          />
        </label>
        <label>
          Descriere
          <textarea rows={5} value={values.descriere} onChange={set('descriere')} maxLength={5000} required />
        </label>
        <button className="btn btn--holly" disabled={busy}>
          {busy ? 'Se salvează…' : event ? 'Salvează modificările' : 'Creează evenimentul'}
        </button>
      </form>
    </Modal>
  );
}
