import nogletal from '../data/nogletal.json';

/**
 * Hero-sektionen: reformens kontekst, dato, og seneste observation.
 * Sætter tonen for resten af dashboardet.
 */
function formatDanishMonth(isoDate) {
  const months = [
    'januar', 'februar', 'marts', 'april', 'maj', 'juni',
    'juli', 'august', 'september', 'oktober', 'november', 'december',
  ];
  const d = new Date(isoDate);
  return `${months[d.getMonth()]} ${d.getFullYear()}`;
}

export default function Hero() {
  const reformMaaned = formatDanishMonth(nogletal.reform_dato);
  const senesteMaaned = formatDanishMonth(nogletal.seneste_maaned);

  return (
    <header className="hero container">
      <span className="eyebrow">Policy-evaluering · Beløbsreformen 2023</span>
      <h1>Lønkravet faldt. Rekrutteringen steg markant.</h1>
      <p className="lede">
        Den 1. april 2023 blev beløbsordningens lønkrav sænket fra 465.000 til
        375.000 kr., og en ny supplerende beløbsordning blev indført. Dette
        dashboard måler effekten på antallet af udenlandske statsborgere med
        lønindkomst i Danmark via interrupted time series og
        difference-in-differences på månedlige data fra Jobindsats.dk.
      </p>
      <p className="meta">
        Reformdato: {reformMaaned} · Seneste observation: {senesteMaaned} ·
        Kilde: Jobindsats.dk (Styrelsen for Arbejdsmarked og Rekruttering)
      </p>
    </header>
  );
}
