import Hero from './components/Hero.jsx';
import KPICards from './components/KPICards.jsx';
import TidsserieChart from './components/TidsserieChart.jsx';
import SammensaetningChart from './components/SammensaetningChart.jsx';
import DidChart from './components/DidChart.jsx';
import RegressionTable from './components/RegressionTable.jsx';
import Methodology from './components/Methodology.jsx';

/**
 * Policy-evalueringsdashboard for beløbsreformen 2023.
 * Enkel, scrollbar side med seks analytiske sektioner.
 */
export default function App() {
  return (
    <div className="app">
      <Hero />

      <section aria-labelledby="nogletal-heading">
        <div className="section-header container">
          <span className="eyebrow">Hovedresultater</span>
          <h2 id="nogletal-heading">Fire tal fra analysen</h2>
          <p>
            Reformens effekt er målt på fire mål: en direkte
            difference-in-differences (DiD) mod en EU/EØS-kontrolgruppe, et
            interrupted-time-series (ITS) niveauspring, ren netto-tilvækst
            gennem den nye supplerende ordning, og den samlede ændring i
            behandlingsgruppens størrelse.
          </p>
        </div>
        <div className="container">
          <KPICards />
        </div>
      </section>

      <section aria-labelledby="tidsserie-heading">
        <div className="section-header container">
          <span className="eyebrow">Udvikling over tid</span>
          <h2 id="tidsserie-heading">Behandling og kontrol, 2019–2026</h2>
          <p>
            Månedsdata for behandlingsgruppen (beløbs- og fast track-ordninger)
            og EU/EØS-kontrolgruppen. Bruttotallene viser størrelsesforholdet
            mellem grupperne. Reformens virkning ses tydeligst i den
            indekserede DiD-visualisering længere nede.
          </p>
        </div>
        <div className="container">
          <TidsserieChart />
        </div>
      </section>

      <section aria-labelledby="sammensaetning-heading">
        <div className="section-header container">
          <span className="eyebrow">Sammensætning</span>
          <h2 id="sammensaetning-heading">Hvor kommer væksten fra?</h2>
          <p>
            Behandlingsgruppen består af fire ordninger. Den nye supplerende
            beløbsordning og det supplerende fast track-spor blev indført ved
            reformen i april 2023 — før det var begge nul. Figuren viser at
            de nye ordninger står for hovedparten af netto-væksten, hvilket
            tyder på at reformen har genereret ny rekruttering fremfor at
            flytte eksisterende ansøgere rundt mellem ordninger.
          </p>
        </div>
        <div className="container">
          <SammensaetningChart />
        </div>
      </section>

      <section aria-labelledby="did-heading">
        <div className="section-header container">
          <span className="eyebrow">Kausal identifikation</span>
          <h2 id="did-heading">Difference-in-differences: den kontrafaktiske bane</h2>
          <p>
            Ved at indeksere begge grupper til 100 i marts 2023 kan deres
            relative vækst sammenlignes direkte. Efter reformen divergerer
            behandlingsgruppen tydeligt fra kontrolgruppen — afstanden mellem
            linjerne er det estimerede DiD-effekt, betinget af at grupperne
            ville have udviklet sig parallelt i fravær af reformen.
          </p>
        </div>
        <div className="container">
          <DidChart />
        </div>
      </section>

      <section aria-labelledby="regression-heading">
        <div className="section-header container">
          <span className="eyebrow">Regressionstabeller</span>
          <h2 id="regression-heading">Model-output</h2>
          <p>
            Punktestimater, standardfejl, t-statistik og p-værdier for begge
            modeller. ITS-modellen er estimeret på antallet af personer,
            DiD-modellen på indekstallene. Tre stjerner betegner p &lt; 0,001.
          </p>
        </div>
        <div className="container">
          <RegressionTable />
        </div>
      </section>

      <section aria-labelledby="metode-heading">
        <div className="section-header container">
          <span className="eyebrow">Metode og forbehold</span>
          <h2 id="metode-heading">Sådan er analysen lavet</h2>
          <p>
            Datakilder, gruppedefinitioner, identifikationsstrategi og
            centrale antagelser. Afslutningsvis konklusion på analysen.
          </p>
        </div>
        <div className="container">
          <Methodology />
        </div>
      </section>

      <footer className="container site-footer">
        <p>
          <strong>Datakilde:</strong> Jobindsats.dk (STAR). Seneste observation:{' '}
          {new Date('2026-01-01').toLocaleDateString('da-DK', {
            month: 'long',
            year: 'numeric',
          })}
          . Analyse og visualisering: Victor Marques Fejø, april 2026.
        </p>
      </footer>
    </div>
  );
}
