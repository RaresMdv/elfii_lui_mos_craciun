import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api/client.js';
import AppBar from '../components/AppBar.jsx';
import LetterCard from '../components/LetterCard.jsx';
import Pagination from '../components/Pagination.jsx';
import Spinner from '../components/Spinner.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { useToast } from '../context/ToastContext.jsx';
import { formatEventDate } from '../utils/format.js';

const PAGE_SIZE = 9;

export default function Home() {
  const { user } = useAuth();
  const toast = useToast();

  const [page, setPage] = useState(1);
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [openId, setOpenId] = useState(null);
  const [claimingId, setClaimingId] = useState(null);
  const [loginPromptId, setLoginPromptId] = useState(null);
  const [events, setEvents] = useState([]);
  const [needs, setNeeds] = useState([]);

  // Evenimentele apropiate sunt publice; dacă nu se încarcă, pagina funcționează normal fără ele.
  useEffect(() => {
    api.listEvents({ period: 'present', limit: 3 }).then((res) => setEvents(res.items)).catch(() => {});
    api.listNeeds().then(setNeeds).catch(() => {});
  }, []);

  const handleDonate = async (needId) => {
  if (!user) {
    toast.error('Autentifică-te ca să poți contribui la o necesitate.');
    return;
  }
  try {
    const updated = await api.donateNeed(needId, 1);
    setNeeds((prev) => prev.map((n) => (n.id === needId ? updated : n)));
    toast.success('Mulțumim! Contribuția ta a fost înregistrată.');
  } catch (e) {
    toast.error(e.message);
  }
};

  const load = useCallback(async (p) => {
    setLoading(true);
    setError('');
    try {
      const res = await api.listLetters(p, PAGE_SIZE);
      // Dacă pagina curentă a rămas goală (ex. ultima scrisoare a fost luată), mergem înapoi.
      if (res.items.length === 0 && p > 1) {
        setPage(res.total_pages);
        return;
      }
      setData(res);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load(page);
  }, [page, load]);

  const changePage = (p) => {
    setOpenId(null);
    setLoginPromptId(null);
    setPage(p);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const toggle = (id) => {
    setOpenId((cur) => (cur === id ? null : id));
    setLoginPromptId(null);
  };

  const claim = async (letter) => {
    if (!user) {
      setLoginPromptId(letter.id);
      toast.info('Trebuie să te conectezi pentru a alege o scrisoare.');
      return;
    }
    setClaimingId(letter.id);
    try {
      const claimed = await api.claimLetter(letter.id);
      toast.success(`Ai rezervat scrisoarea lui ${claimed.nume}. O găsești în profilul tău.`);
      setOpenId(null);
      await load(page);
    } catch (e) {
      toast.error(e.message);
      await load(page); // lista poate fi depășită (alt elf a luat-o între timp)
    } finally {
      setClaimingId(null);
    }
  };

  // Doar elfii (și vizitatorii, care primesc mesajul de conectare) văd butonul de selectare.
  const canClaim = !user || user.role === 'user';

  return (
    <div className="home">
      <section className="hero">
        <h1>Scrisori către Moș Crăciun</h1>
        <p>
          Fiecare scrisoare vine de la un copil care așteaptă un cadou. Alege una, o rezervi pentru
          3 zile, iar cadoul tău ajunge la el.
        </p>
        {data && (
          <p className="hero__count">
            {data.total === 0 ? 'Nicio scrisoare disponibilă acum.' : `${data.total} scrisori așteaptă un elf.`}
          </p>
        )}
      </section>

      <AppBar />

      {events.length > 0 && (
        <section className="events-strip" aria-label="Evenimente apropiate">
          <div className="events-strip__head">
            <h2>Evenimente apropiate</h2>
            <Link to="/events">Vezi toate →</Link>
          </div>
          <ul className="events-strip__list">
            {events.map((ev) => (
              <li key={ev.id}>
                <Link to={`/events/${ev.id}`} className="events-strip__item">
                  <span className="events-strip__date">
                    {ev.status === 'ongoing' ? 'În desfășurare acum' : formatEventDate(ev.data)}
                  </span>
                  <strong>{ev.title}</strong>
                  <span className="muted">{ev.locatie}</span>
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}

      <section style={{ marginTop: '2.5rem' }}>
  <h2>Obiecte necesare & Donații</h2>
  <p className="muted">Lucruri urgente de care au nevoie copiii și atelierul lui Moș Crăciun.</p>
  {needs.length === 0 ? (
    <p className="muted">Momentan nu sunt listate necesități suplimentare.</p>
  ) : (
    <div className="tiles" style={{ marginTop: '1rem' }}>
      {needs.map((n) => {
        const fulfilled = n.cantitate_donata >= n.cantitate_necesara;
        return (
          <article key={n.id} className="card" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span className="badge badge--unclaimed">{n.categorie}</span>
              <span className="muted">
                {n.letter_nume ? `Pentru ${n.letter_nume}` : 'Necesitate generală'}
              </span>
            </div>
            <h3 style={{ margin: '0.25rem 0 0' }}>{n.titlu}</h3>
            {n.descriere && <p className="muted">{n.descriere}</p>}
            <p style={{ marginTop: 'auto', fontWeight: 600 }}>
              Strânse: {n.cantitate_donata} / {n.cantitate_necesara} buc.
            </p>
            <button
              type="button"
              className={fulfilled ? 'btn btn--outline' : 'btn btn--holly'}
              disabled={fulfilled}
              onClick={() => handleDonate(n.id)}
            >
              {fulfilled ? 'Necesar îndeplinit ✓' : 'Donează 1 buc.'}
            </button>
          </article>
        );
      })}
    </div>
  )}
</section>

      {error && (
        <div className="notice notice--error" role="alert">
          {error}
          <button type="button" className="btn btn--small" onClick={() => load(page)}>Reîncearcă</button>
        </div>
      )}

      {loading && !data ? (
        <Spinner />
      ) : (
        <>
          {data && data.items.length === 0 && !error && (
            <div className="empty">
              <h2>Toate scrisorile au fost alese</h2>
              <p>Revino curând: scrisorile nelivrate la timp se întorc în listă.</p>
            </div>
          )}

          <div className={`letters ${loading ? 'is-loading' : ''}`}>
            {data?.items.map((letter) => (
              <LetterCard
                key={letter.id}
                letter={letter}
                open={openId === letter.id}
                onToggle={() => toggle(letter.id)}
              >
                {canClaim && (
                  <div className="letter__actions">
                    <button
                      type="button"
                      className="btn btn--holly"
                      disabled={claimingId === letter.id}
                      onClick={() => claim(letter)}
                    >
                      {claimingId === letter.id ? 'Se rezervă…' : 'Vreau să fac eu cadoul acesta'}
                    </button>
                    {loginPromptId === letter.id && (
                      <p className="letter__hint" role="alert">
                        Trebuie să te conectezi pentru a alege o scrisoare.{' '}
                        <Link to="/login" state={{ from: '/' }}>Conectează-te</Link> sau{' '}
                        <Link to="/register">creează un cont</Link>.
                      </p>
                    )}
                  </div>
                )}
              </LetterCard>
            ))}
          </div>

          {data && <Pagination page={data.page} totalPages={data.total_pages} onChange={changePage} />}
        </>
      )}
    </div>
  );
}
