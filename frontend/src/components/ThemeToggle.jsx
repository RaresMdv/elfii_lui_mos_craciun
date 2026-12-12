import { useTheme } from '../context/ThemeContext.jsx';

function TreeIcon() {
  return (
    <svg viewBox="0 0 24 24" width="26" height="26" fill="currentColor" aria-hidden="true">
      <path d="M12 2l5 6h-2.5l4 5h-3l4 5H4.5l4-5h-3l4-5H7z" />
      <rect x="10.5" y="18" width="3" height="4" rx=".6" />
    </svg>
  );
}

function SunIcon() {
  return (
    <svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
      <circle cx="12" cy="12" r="4" />
      <path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" />
    </svg>
  );
}

/** Buton rotund fix într-un colț: comută între tema normală și tema de Crăciun. */
export default function ThemeToggle() {
  const { isChristmas, toggleTheme } = useTheme();
  const label = isChristmas ? 'Revino la tema normală' : 'Activează tema de Crăciun';

  return (
    <button
      type="button"
      className="theme-toggle"
      onClick={toggleTheme}
      aria-label={label}
      aria-pressed={isChristmas}
      title={label}
    >
      <span key={isChristmas ? 'sun' : 'tree'} className="theme-toggle__icon">
        {isChristmas ? <SunIcon /> : <TreeIcon />}
      </span>
    </button>
  );
}
