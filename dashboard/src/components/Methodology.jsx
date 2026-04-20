import nogletal from '../data/nogletal.json';

/**
 * Metodeafsnit: forklaring af reformen, datakilder, definitioner af
 * behandlings- og kontrolgruppe, identifikationsstrategi og begrænsninger.
 */

export default function Methodology() {
  return (
    <div className="method-grid">
      <div className="method-card">
        <h3>Reformens indhold</h3>
        <p>
          Pr. 1. april 2023 gennemførte Folketinget tre centrale ændringer:
          (1) lønkravet på beløbsordningen blev nedsat fra 465.000 kr. til
          375.000 kr. årligt (2023-niveau), (2) formodningsreglen — der
          tidligere begrænsede adgangen til bestemte erhverv — blev afskaffet,
          og (3) en ny <em>supplerende beløbsordning</em> blev oprettet som
          særskilt opholdskategori. Reformen omfatter også et tilsvarende
          supplerende fast track-spor.
        </p>
      </div>

      <div className="method-card">
        <h3>Datakilde</h3>
        <p>
          Månedlige registerdata fra <strong>Jobindsats.dk</strong> (STAR),
          fordelt på opholdsgrundlag. Regressionerne bruger{' '}
          {nogletal.its.n_obs} månedlige observationer (januar 2019 – december
          2025); dashboardets figurer viser data frem til januar 2026. Målet
          er headcount, og data er filtreret til totalrækken pr. periode for
          at undgå dobbelttælling af bopælsdimensioner.
        </p>
      </div>

      <div className="method-card">
        <h3>Behandlings- og kontrolgruppe</h3>
        <p>
          <strong>Behandling:</strong> Beløbsordningen, den nye supplerende
          beløbsordning, Fast track – beløbssporet, og Fast track –
          supplerende beløbsspor.
        </p>
        <p>
          <strong>Kontrol:</strong> EU/EØS-borgere med lønarbejde eller
          selvstændig erhverv efter opholdsbekendtgørelsen. Gruppen er ikke
          påvirket af beløbsreformen, men er underlagt samme makroøkonomiske
          forhold — og er dermed en egnet kontrafaktual.
        </p>
      </div>

      <div className="method-card">
        <h3>Identifikation</h3>
        <p>
          To komplementære strategier:
        </p>
        <p>
          <strong>ITS</strong> (Interrupted Time Series) modellerer
          behandlingsgruppens niveau og trend med et struktureltbrud ved
          reformen. Niveauspringet måler det umiddelbare hop (+2.114 personer),
          trend-ændringen måler den vedvarende hældningsforskel.
        </p>
        <p>
          <strong>DiD</strong> (Difference-in-Differences) sammenligner
          behandlings- og kontrolgruppens relative vækst (indekseret til marts
          2023 = 100). Interaktionsleddet er det kausale estimat, betinget af
          at grupperne fulgte parallelle trends før reformen.
        </p>
      </div>

      <div className="method-card">
        <h3>Antagelser og begrænsninger</h3>
        <p>
          <strong>Parallelle trends — delvist opfyldt:</strong> I pre-reform-perioden
          stiger behandlingsgruppen hurtigere end kontrolgruppen i indekserede
          termer. DiD-estimatet kan derfor overvurdere effekten en smule, da
          en del af post-reform-divergensen kunne afspejle forskellige
          underliggende trends.
        </p>
        <p>
          <strong>Ingen spillover:</strong> Kontrolgruppens rekruttering
          antages upåvirket af reformen. Rimeligt, da ordningerne retter sig
          mod forskellige grupper (tredjelands- vs. EU/EØS-borgere).
        </p>
        <p>
          <strong>Kun headcount:</strong> Data måler antal personer, ikke
          løn, branche eller opholdslængde. De observerede mønstre kan også
          påvirkes af generel arbejdskraftsmangel og globale
          migrationsmønstre.
        </p>
      </div>

      <div className="method-card method-card--conclusion">
        <h3>Konklusion</h3>
        <p>
          Beløbsreformen har haft en stor, statistisk signifikant og
          vedvarende effekt på rekrutteringen af udenlandsk arbejdskraft via
          beløbssporene. Den nye supplerende beløbsordning tegner sig for
          størstedelen af netto-væksten, hvilket tyder på at reformen har
          tiltrukket ny arbejdskraft fremfor at fortrænge eksisterende
          ansøgere fra den gamle ordning.
        </p>
        <p>
          Tre år efter reformen er behandlingsgruppen vokset med{' '}
          <strong>
            {nogletal.behandlingsgruppe.aendring_pct.toString().replace('.', ',')} %
          </strong>{' '}
          mens den sammenlignelige EU/EØS-kontrolgruppe har haft en mere
          afdæmpet udvikling — differencen udgør det estimerede DiD-effekt på{' '}
          <strong>
            +{nogletal.did.estimat_indekspoint.toString().replace('.', ',')} indekspoint
          </strong>
          .
        </p>
      </div>
    </div>
  );
}
