import { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { api } from '../api/client.js';
import EventForm from '../components/EventForm.jsx';
import Spinner from '../components/Spinner.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { useToast } from '../context/ToastContext.jsx';
import { EVENT_STATUS_LABELS, formatEventRange } from '../utils/format.js';

export default function EventDetail() {
  const { eventId } = useParams();
  const { user } = useAuth();
  const toast = useToast();
  const navigate = useNavigate();
  const isAdmin = ['superadmin', 'moderator'].includes(user?.role);

  const [event, setEvent] = useState(null);
  const [error, setError] = useState('');
  const [editing, setEditing] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const [deleting, setDeleting] = useState(false);

  const load = useCallback(async () => {
    setError('');
    try {
      setEvent(await api.getEvent(eventId));
    } catch (e) {
      setError(e.message);
    }
  }, [eventId]);

  useEffect(() => {
    setEvent(null);
    load();
  }, [load]);

  const remove = async () => {
    setDeleting(true);
    try {
      await api.deleteEvent(event.id);
      toast.success('Evenimentul a fost șters.');
      navigate(event.status === 'past' ? '/events?tab=past' : '/events', { replace: true });
    } catch (e) {
      toast.error(e.message);
      setDeleting(false);
    }
  };

  const backTo = event?.status === 'past' ? '/events?tab=past' : '/events';

  return (
    <div className="event-detail">
      <Link to={backTo} className="event-detail__back">← Înapoi la evenimente</Link>

      {error && (
        <div className="notice notice--error" role="alert">
          {error}
          <button type="button" className="btn btn--small" onClick={load}>Reîncearcă</button>
        </div>
      )}

      {!event && !error && <Spinner />}

      {event && (
        <article className={`event-detail__card event--${event.status}`}>
          {event.image_url && <img className="event-detail__image" src={event.image_url} alt="" />}
          <div className="event-detail__body">
            <span className={`badge badge--event-${event.status}`}>{EVENT_STATUS_LABELS[event.status]}</span>
            <h1>{event.title}</h1>
            <dl className="event-detail__meta">
              <div>
                <dt>Când</dt>
                <dd className="event__when">{formatEventRange(event.data, event.data_sfarsit)}</dd>
              </div>
              <div>
                <dt>Unde</dt>
                <dd>📍 {event.locatie}</dd>
              </div>
            </dl>
            <p className="event__desc">{event.descriere}</p>

            {isAdmin && (
              <div className="event__admin">
                {confirming ? (
                  <>
                    <span>Ștergi definitiv acest eveniment?</span>
                    <button type="button" className="btn btn--danger btn--compact" disabled={deleting} onClick={remove}>
                      {deleting ? 'Se șterge…' : 'Da, șterge'}
                    </button>
                    <button type="button" className="btn btn--outline btn--compact" onClick={() => setConfirming(false)}>
                      Nu
                    </button>
                  </>
                ) : (
                  <>
                    <button type="button" className="btn btn--outline btn--compact" onClick={() => setEditing(true)}>
                      Editează
                    </button>
                    <button type="button" className="link-btn link-btn--danger" onClick={() => setConfirming(true)}>
                      Șterge
                    </button>
                  </>
                )}
              </div>
            )}
          </div>
        </article>
      )}

      {editing && (
        <EventForm
          event={event}
          onClose={() => setEditing(false)}
          onSaved={(saved) => {
            setEditing(false);
            setEvent(saved);
          }}
        />
      )}
    </div>
  );
}
