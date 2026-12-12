import { NavLink } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';

/** Bara de acces rapid de pe prima pagină: scurtături către toate ferestrele aplicației, în funcție de rol. */
function buildItems(user) {
  const items = [
    { to: '/', end: true, icon: '✉', label: 'Scrisori', hint: 'Alege un cadou' },
    { to: '/events', icon: '★', label: 'Evenimente', hint: 'Ce urmează' },
  ];

  if (!user) {
    items.push(
      { to: '/login', icon: '→', label: 'Conectare', hint: 'Am deja cont' },
      { to: '/register', icon: '+', label: 'Creează cont', hint: 'Devino elf' },
    );
    return items;
  }

  items.push({ to: `/profile/${user.id}`, icon: '☺', label: 'Profilul meu', hint: user.role === 'user' ? 'Scrisorile mele' : 'Contul meu' });
  if (user.role === 'superadmin') items.push({ to: '/crud', icon: '⚙', label: 'Administrare', hint: 'Scrisori și utilizatori' });
  if (user.role === 'receptionist') items.push({ to: '/find-letter', icon: '⌕', label: 'Caută scrisoare', hint: 'După ID' });
  return items;
}

export default function AppBar() {
  const { user } = useAuth();
  return (
    <nav className="appbar" aria-label="Toate paginile aplicației">
      {buildItems(user).map((item) => (
        <NavLink key={item.to} to={item.to} end={item.end} className="appbar__item">
          <span className="appbar__icon" aria-hidden="true">{item.icon}</span>
          <span className="appbar__text">
            <strong>{item.label}</strong>
            <small>{item.hint}</small>
          </span>
        </NavLink>
      ))}
    </nav>
  );
}
