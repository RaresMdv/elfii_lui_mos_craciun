import { useCallback, useEffect, useState } from 'react';
import { api } from '../api/client.js';
import Modal from '../components/Modal.jsx';
import Spinner from '../components/Spinner.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { useToast } from '../context/ToastContext.jsx';
import { formatEventDate, parseDate, toDatetimeLocal } from '../utils/format.js';

const EMPTY = { title: '', descriere: '', locatie: '', data: '' };

function EventForm({ event, onSaved, onClose }) {
  const toast = useToast();
  const [values, setValues] = useState(
    event
      ? { title: event.title, descriere: event.descriere, locatie: event.locatie, data: toDatetimeLocal(event.data) }
      : EMPTY,
  );
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setValues((v) => ({ ...v, [k]: e.target.value }));

  const submit = async (e) => {
    e.preventDefault();
    setError('');
    const when = new Date(values.data);
    if (Number.isNaN(when.getTime())) return setError('Alege o dată și o oră valide.');
    const payload = {
      title: values.title.trim(),
      descriere: values.descriere.trim(),
      locatie: values.locatie.trim(),
      data: when.toISOString(), // include fusul orar, deci nu depindem de setările serverului
    };
    setBusy(true);
    try {
      if (event) await api.updateEvent(event.id, payload);
      else await api.createEvent(payload);
      toast.success(event ? 'Evenimentul a fost actualizat.' : 'Evenimentul a fost creat.');
      onSaved();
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
        <label>
          Data și ora
          <input type="datetime-local" value={values.data} onChange={set('data')} required />
        </label>
        <label>
          Descriere
          <textarea rows={4} value={values.descriere} onChange={set('descriere')} required />
        </label>
        <button className="btn btn--holly" disabled={busy}>
          {busy ? 'Se salvează…' : event ? 'Salvează modificările' : 'Creează evenimentul'}
        </button>
      </form>
    </Modal>
  );
}

function EventCard({ event, isAdmin, past, onEdit, onDelete, deleting, confirming, setConfirming }) {
  const d = parseDate(event.data);
  return (
    <article className={`event ${past ? 'event--past' : ''}`}>
      <div className="event__date" aria-hidden="true">
        <b>{d ? d.getDate() : '—'}</b>
        <span>{d ? d.toLocaleString('ro-RO', { month: 'short' }) : ''}</span>
      </div>
      <div className="event__body">
        <h3>{event.title}</h3>
        <p className="event__when">{formatEventDate(event.data)}</p>
        <p className="event__where">📍 {event.locatie}</p>
        <p className="event__desc">{event.descriere}</p>

        {isAdmin &&
          (confirming ? (
            <div className="event__admin">
              <span>Ștergi „{event.title}”?</span>
              <button type="button" className="btn btn--danger btn--compact" disabled={deleting} onClick={onDelete}>
                {deleting ? 'Se șterge…' : 'Da, șterge'}
              </button>
              <button type="button" className="btn btn--outline btn--compact" onClick={() => setConfirming(null)}>
                Nu
              </button>
            </div>
          ) : (
            <div className="event__admin">
              <button type="button" className="link-btn" onClick={onEdit}>Editează</button>
              <button type="button" className="link-btn link-btn--danger" onClick={() => setConfirming(event.id)}>Șterge</button>
            </div>
          ))}
      </div>
    </article>
  );
}

export default function Events() {
  const { user } = useAuth();
  const toast = useToast();
  const isAdmin = ['superadmin', 'moderator'].includes(user?.role);

  const [events, setEvents] = useState(null);
  const [error, setError] = useState('');
  const [editing, setEditing] = useState(null); // null | 'new' | event
  const [confirmId, setConfirmId] = useState(null);
  const [deletingId, setDeletingId] = useState(null);

  const load = useCallback(async () => {
    try {
      setEvents(await api.listEvents());
      setError('');
    } catch (e) {
      setError(e.message);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const remove = async (ev) => {
    setDeletingId(ev.id);
    try {
      await api.deleteEvent(ev.id);
      toast.success('Evenimentul a fost șters.');
      setConfirmId(null);
      await load();
    } catch (e) {
      toast.error(e.message);
    } finally {
      setDeletingId(null);
    }
  };

  const now = Date.now();
  const upcoming = (events || []).filter((e) => (parseDate(e.data)?.getTime() ?? 0) >= now);
  const past = (events || []).filter((e) => (parseDate(e.data)?.getTime() ?? 0) < now).reverse();

  const renderCard = (ev, isPast) => (
    <EventCard
      key={ev.id}
      event={ev}
      past={isPast}
      isAdmin={isAdmin}
      onEdit={() => setEditing(ev)}
      onDelete={() => remove(ev)}
      deleting={deletingId === ev.id}
      confirming={confirmId === ev.id}
      setConfirming={setConfirmId}
    />
  );

  return (
    <div className="events">
      <div className="events__head">
        <div>
          <h1>Evenimente</h1>
          <p className="muted">Întâlniri, colecte și serbări organizate de fundație.</p>
        </div>
        {isAdmin && (
          <button type="button" className="btn btn--holly" onClick={() => setEditing('new')}>
            + Eveniment nou
          </button>
        )}
      </div>

      {error && (
        <div className="notice notice--error" role="alert">
          {error}
          <button type="button" className="btn btn--small" onClick={load}>Reîncearcă</button>
        </div>
      )}

      {!events && !error && <Spinner />}

      {events && events.length === 0 && (
        <div className="empty">
          <h2>Niciun eveniment deocamdată</h2>
          <p>{isAdmin ? 'Creează primul eveniment cu butonul de mai sus.' : 'Revino curând pentru noutăți.'}</p>
        </div>
      )}

      {upcoming.length > 0 && (
        <section>
          <h2 className="events__section">Urmează</h2>
          <div className="events__list">{upcoming.map((e) => renderCard(e, false))}</div>
        </section>
      )}

      {past.length > 0 && (
        <section>
          <h2 className="events__section">Evenimente trecute</h2>
          <div className="events__list">{past.map((e) => renderCard(e, true))}</div>
        </section>
      )}

      {editing && (
        <EventForm
          event={editing === 'new' ? null : editing}
          onClose={() => setEditing(null)}
          onSaved={() => {
            setEditing(null);
            load();
          }}
        />
      )}
    </div>
  );
}
