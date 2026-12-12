import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';

const STORAGE_KEY = 'elfii_theme';
export const THEMES = { DEFAULT: 'default', CHRISTMAS: 'christmas' };

const ThemeContext = createContext(null);

function readInitialTheme() {
  try {
    return localStorage.getItem(STORAGE_KEY) === THEMES.CHRISTMAS ? THEMES.CHRISTMAS : THEMES.DEFAULT;
  } catch {
    return THEMES.DEFAULT; // localStorage poate fi blocat (mod privat etc.)
  }
}

export function ThemeProvider({ children }) {
  const [theme, setTheme] = useState(readInitialTheme);
  const animTimer = useRef(null);

  // aplică tema pe <html data-theme="..."> și o salvează
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    try {
      localStorage.setItem(STORAGE_KEY, theme);
    } catch {
      /* ignorăm */
    }
  }, [theme]);

  const toggleTheme = useCallback(() => {
    // clasa temporară activează tranziția lină a culorilor (vezi .theme-anim în CSS)
    const root = document.documentElement;
    root.classList.add('theme-anim');
    clearTimeout(animTimer.current);
    animTimer.current = setTimeout(() => root.classList.remove('theme-anim'), 700);
    setTheme((t) => (t === THEMES.CHRISTMAS ? THEMES.DEFAULT : THEMES.CHRISTMAS));
  }, []);

  const value = useMemo(
    () => ({ theme, isChristmas: theme === THEMES.CHRISTMAS, toggleTheme }),
    [theme, toggleTheme],
  );

  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>;
}

export function useTheme() {
  const ctx = useContext(ThemeContext);
  if (!ctx) throw new Error('useTheme trebuie folosit în interiorul ThemeProvider');
  return ctx;
}
