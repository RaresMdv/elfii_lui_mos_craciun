import { genderLabel } from '../utils/format.js';

/**
 * Scrisoare "mică" (listă) care se extinde cu animație de slide când e selectată.
 * `children` = zona de acțiuni (ex. butonul de selectare), randată doar când e extinsă.
 */
export default function LetterCard({ letter, open, onToggle, children }) {
  const panelId = `letter-panel-${letter.id}`;
  return (
    <article className={`letter ${open ? 'is-open' : ''}`}>
      <button
        type="button"
        className="letter__head"
        onClick={onToggle}
        aria-expanded={open}
        aria-controls={panelId}
      >
        <span className="stamp" aria-label={`${letter.varsta} ani`}>
          <b>{letter.varsta}</b>
          <small>ani</small>
        </span>
        <span className="letter__title">
          <span className="letter__name">{letter.nume}</span>
          <span className="letter__meta">{genderLabel(letter.gen)}</span>
        </span>
        <span className="letter__chevron" aria-hidden="true">⌄</span>
      </button>

      {!open && <p className="letter__teaser">{letter.descriere}</p>}

      <div className="letter__more" id={panelId}>
        <div className="letter__more-inner">
          <dl className="facts">
            <div><dt>Scrisoarea nr.</dt><dd>#{letter.id}</dd></div>
            <div><dt>Gen</dt><dd>{genderLabel(letter.gen)}</dd></div>
            <div><dt>Vârstă</dt><dd>{letter.varsta} ani</dd></div>
          </dl>
          <h3 className="letter__wish-title">Ce își dorește {letter.nume}</h3>
          <p className="letter__wish">{letter.descriere}</p>
          {open && children}
        </div>
      </div>
    </article>
  );
}
