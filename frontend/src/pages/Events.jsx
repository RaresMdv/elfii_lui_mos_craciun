import { useCallback, useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { api } from '../api/client.js';
import EventForm from '../components/EventForm.jsx';
import Spinner from '../components/Spinner.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { useToast } from '../context/ToastContext.jsx';
import { EVENT_STATUS_LABELS, formatEventRange, parseDate } from '../utils/format.js';

const PAGE_SIZE = 10;

const TABS = [
  { key: 'present', label: 'Actuale', empty: 'Nu există evenimente programate acum.' },
  { key: 'past', label: 'Trecute', empty: 'Nu există încă evenimente încheiate.' },
];

const isStaff = (user) => ['superadmin', 'moderator'].includes(user?.role);

function EventCard({ event, isAdmin, onEdit, onDelete, deleting, confirming, setConfirming }) {
  const d = parseDate(event.data);
  return (
    <article className={`event event--${event.status}`}>
      <div className="event__date" aria-hidden="true">
        <b>{d ? d.getDate() : '—'}</b>
        <span>{d ? d.toLocaleString('ro-RO', { month: 'short' }) : ''}</span>
        {d && <span>{d.getFullYear()}</span>}
      </div>
      <div className="event__body">
        <div className="event__title-row">
          <h3>
            <Link to={`/events/${event.id}`}>{event.title}</Link>
          </h3>
          <span className={`badge badge--event-${event.status}`}>{EVENT_STATUS_LABELS[event.status]}</span>
        </div>
        <p className="event__when">{formatEventRange(event.data, event.data_sfarsit)}</p>
        <p className="event__where">📍 {event.locatie}</p>
        <p className="event__desc event__desc--clamp">{event.descriere}</p>
        <Link to={`/events/${event.id}`} className="event__more">Detalii →</Link>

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
              <button type="button" className="link-btn link-btn--danger" onClick={() => setConfirming(event.id)}>
                Șterge
              </button>
            </div>
          ))}
      </div>
      {event.image_url && <img className="event__thumb" src={event.image_url} alt="" loading="lazy" />}
    </article>
  );
}

export default function Events() {
  const { user } = useAuth();
  const toast = useToast();
  const isAdmin = isStaff(user);

  const [searchParams, setSearchParams] = useSearchParams();
  const period = searchParams.get('tab') === 'past' ? 'past' : 'present';
  const tab = TABS.find((t) => t.key === period);

  const [items, setItems] = useState(null);
  const [total, setTotal] = useState(0);
  const [counts, setCounts] = useState({ present: null, past: null });
  const [error, setError] = useState('');
  const [loadingMore, setLoadingMore] = useState(false);
  const [editing, setEditing] = useState(null); // null | 'new' | event
  const [confirmId, setConfirmId] = useState(null);
  const [deletingId, setDeletingId] = useState(null);

  // Încarcă prima pagină din tab-ul curent + numărul de evenimente din fiecare tab
  const load = useCallback(async () => {
    setError('');
    try {
      const [current, other] = await Promise.all([
        api.listEvents({ period, limit: PAGE_SIZE }),
        api.listEvents({ period: period === 'past' ? 'present' : 'past', limit: 1 }),
      ]);
      setItems(current.items);
      setTotal(current.total);
      setCounts(
        period === 'past'
          ? { past: current.total, present: other.total }
          : { present: current.total, past: other.total },
      );
    } catch (e) {
      setError(e.message);
    }
  }, [period]);

  useEffect(() => {
    setItems(null);
    setConfirmId(null);
    load();
  }, [load]);

  const loadMore = async () => {
    setLoadingMore(true);
    try {
      const res = await api.listEvents({ period, limit: PAGE_SIZE, offset: items.length });
      setItems((prev) => [...prev, ...res.items.filter((e) => !prev.some((p) => p.id === e.id))]);
      setTotal(res.total);
    } catch (e) {
      toast.error(e.message);
    } finally {
      setLoadingMore(false);
    }
  };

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

      <div className="tabs" role="tablist" aria-label="Filtru evenimente">
        {TABS.map((t) => (
          <button
            key={t.key}
            type="button"
            role="tab"
            aria-selected={period === t.key}
            className={`tabs__tab ${period === t.key ? 'tabs__tab--active' : ''}`}
            onClick={() => setSearchParams(t.key === 'past' ? { tab: 'past' } : {}, { replace: true })}
          >
            {t.label}
            {counts[t.key] !== null && <span className="tabs__count">{counts[t.key]}</span>}
          </button>
        ))}
      </div>

      {error && (
        <div className="notice notice--error" role="alert">
          {error}
          <button type="button" className="btn btn--small" onClick={load}>Reîncearcă</button>
        </div>
      )}

      {!items && !error && <Spinner />}

      {items && items.length === 0 && (
        <div className="empty">
          <h2>{tab.empty}</h2>
          <p>
            {isAdmin && period === 'present'
              ? 'Adaugă un eveniment cu butonul „Eveniment nou”.'
              : 'Revino curând pentru noutăți.'}
          </p>
        </div>
      )}

      {items && items.length > 0 && (
        <div className="events__list">
          {items.map((ev) => (
            <EventCard
              key={ev.id}
              event={ev}
              isAdmin={isAdmin}
              onEdit={() => setEditing(ev)}
              onDelete={() => remove(ev)}
              deleting={deletingId === ev.id}
              confirming={confirmId === ev.id}
              setConfirming={setConfirmId}
            />
          ))}
        </div>
      )}

      {items && items.length < total && (
        <div className="events__more">
          <button type="button" className="btn btn--outline" disabled={loadingMore} onClick={loadMore}>
            {loadingMore ? 'Se încarcă…' : `Arată mai multe (${total - items.length} rămase)`}
          </button>
        </div>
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
