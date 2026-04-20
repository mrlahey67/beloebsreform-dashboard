import nogletal from '../data/nogletal.json';

/**
 * Fire KPI-kort der opsummerer reformens effekt.
 * Drevet af nogletal.json — ingen hardcodede tal.
 */

// Dansk formattering: punktum som tusind-separator, komma som decimal
function formatDanishNumber(n, { decimals = 0, sign = false } = {}) {
  if (n === null || n === undefined || Number.isNaN(n)) return '–';
  const rounded = Number(n.toFixed(decimals));
  const parts = Math.abs(rounded).toLocaleString('da-DK', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  });
  const signChar = rounded > 0 && sign ? '+' : rounded < 0 ? '−' : '';
  return `${signChar}${parts}`;
}

function significanceStars(p) {
  if (p === null || p === undefined) return '';
  if (p < 0.001) return 'p < 0.001';
  if (p < 0.01) return 'p < 0.01';
  if (p < 0.05) return 'p < 0.05';
  return `p = ${p.toFixed(2)}`;
}

export default function KPICards() {
  const didEstimat = nogletal.did.estimat_indekspoint;
  const didSe = nogletal.did.se;
  const didP = nogletal.did.p_vaerdi;

  const itsNiveau = nogletal.its.niveauspring;
  const itsP = nogletal.its.niveauspring_p;

  const supplSeneste = nogletal.supplerende_ordning.seneste_vaerdi;
  const supplStart = nogletal.supplerende_ordning.start_dato;

  const behandlingVaekst = nogletal.behandlingsgruppe.aendring_pct;
  const behandlingAbs = nogletal.behandlingsgruppe.aendring_absolut;

  return (
    <div className="kpi-grid">
      <div className="kpi-card" data-accent="primary">
        <div className="label">DiD-estimat</div>
        <div className="value">
          {formatDanishNumber(didEstimat, { decimals: 2, sign: true })}
          <span className="unit">indeks­point</span>
        </div>
        <div className="sublabel">
          Behandlingsgruppen voksede signifikant mere end kontrolgruppen efter
          reformen. SE = {formatDanishNumber(didSe, { decimals: 2 })}
          <span className="significance">{significanceStars(didP)}</span>
        </div>
      </div>

      <div className="kpi-card" data-accent="reform">
        <div className="label">Niveauspring ved reform</div>
        <div className="value">
          {formatDanishNumber(itsNiveau, { sign: true })}
          <span className="unit">personer</span>
        </div>
        <div className="sublabel">
          ITS-model: umiddelbart hop i behandlingsgruppen, 1. april 2023.
          <span className="significance">{significanceStars(itsP)}</span>
        </div>
      </div>

      <div className="kpi-card" data-accent="growth">
        <div className="label">Supplerende beløbsordning</div>
        <div className="value">
          {formatDanishNumber(supplSeneste)}
          <span className="unit">personer</span>
        </div>
        <div className="sublabel">
          Ordningen eksisterede ikke før reformen. Start:{' '}
          {new Date(supplStart).toLocaleDateString('da-DK', {
            month: 'long',
            year: 'numeric',
          })}
          . Ren netto-effekt.
        </div>
      </div>

      <div className="kpi-card" data-accent="primary">
        <div className="label">Samlet vækst, behandlingsgruppe</div>
        <div className="value">
          {formatDanishNumber(behandlingVaekst, { decimals: 1, sign: true })}
          <span className="unit">%</span>
        </div>
        <div className="sublabel">
          12 måneder post- vs. 12 måneder pre-reform. Absolut:{' '}
          {formatDanishNumber(behandlingAbs, { sign: true })} personer i
          gennemsnit pr. måned.
        </div>
      </div>
    </div>
  );
}
