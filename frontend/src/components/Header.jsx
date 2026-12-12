import { Link, NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';
import { ROLE_LABELS } from '../utils/format.js';

export default function Header() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <header className="header">
      <div className="header__inner">
        <Link to="/" className="brand">
          <span className="brand__mark" aria-hidden="true">✉</span>
          Elfii lui Moș Crăciun
        </Link>

        <nav className="nav" aria-label="Navigare principală">
          <NavLink to="/" end>Scrisori</NavLink>
          <NavLink to="/events">Evenimente</NavLink>
          {['superadmin', 'moderator'].includes(user?.role) && <NavLink to="/crud">Administrare</NavLink>}
          {user?.role === 'receptioner' && <NavLink to="/find-letter">Caută scrisoare</NavLink>}
        </nav>

        <div className="header__actions">
          {user ? (
            <>
              <NavLink to={`/profile/${user.id}`} className="profile-chip">
                <span className="profile-chip__name">{user.username}</span>
                <span className="profile-chip__role">{ROLE_LABELS[user.role]}</span>
              </NavLink>
              <button type="button" className="btn btn--ghost-light" onClick={handleLogout}>
                Deconectare
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="btn btn--ghost-light">Conectare</Link>
              <Link to="/register" className="btn btn--gold">Creează cont</Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
