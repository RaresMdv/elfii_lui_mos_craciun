import { Link, NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';
import WhiswellLogo, { useBrandTheme } from './WhiswellLogo.jsx';

export default function Header() {
  const { user, logout } = useAuth();
  const { roles } = useBrandTheme();
  const navigate = useNavigate();

  const canAdmin = user?.role === 'superadmin' || user?.role === 'admin';

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  return (
    <header className="whiswell-header">
      <div className="whiswell-header__glow" aria-hidden="true" />
      <div className="whiswell-header__inner">
        <div className="whiswell-header__left">
          <Link to="/" className="whiswell-header__brand">
            <WhiswellLogo size={40} />
          </Link>

          <nav className="whiswell-header__nav" aria-label="Navigare principală">
            <NavLink to="/" end className="whiswell-header__link">
              Scrisori
            </NavLink>
            <NavLink to="/events" className="whiswell-header__link">
              Evenimente
            </NavLink>
            {canAdmin && (
              <NavLink to="/admin" className="whiswell-header__link">
                Administrare
              </NavLink>
            )}
          </nav>
        </div>

        <div className="whiswell-header__actions">
          {user ? (
            <>
              <Link to="/profile" className="whiswell-header__user">
                <span className="whiswell-header__user-name">{user.username}</span>
                <span className="whiswell-header__user-role">
                  {roles[user.role] || user.role}
                </span>
              </Link>
              <button
                type="button"
                onClick={handleLogout}
                className="whiswell-header__btn whiswell-header__btn--ghost"
              >
                Deconectare
              </button>
            </>
          ) : (
            <>
              <Link
                to="/login"
                className="whiswell-header__btn whiswell-header__btn--ghost"
              >
                Conectare
              </Link>
              <Link
                to="/register"
                className="whiswell-header__btn whiswell-header__btn--primary"
              >
                Creează cont
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}