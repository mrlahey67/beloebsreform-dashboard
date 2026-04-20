# Beløbsreformen 2023 — Policy-evalueringsdashboard

Interaktivt dashboard der måler effekten af den danske *beløbsreform* (1. april 2023) på rekrutteringen af udenlandsk arbejdskraft. Bygget med Vite + React + Recharts.

## Arkitektur

- **Datapipeline** (Python, i mappen ovenfor): `export_dashboard_data.py` læser Jobindsats-eksport, renser den, kører ITS- og DiD-regressioner, og producerer fem JSON-filer til `dashboard_data/`.
- **Dashboard** (denne mappe): React-app der importerer JSON'erne direkte fra `src/data/` og bygger visualiseringer ovenpå.

## Udvikling

```bash
cd dashboard
npm install
npm run dev
```

Åbn `http://localhost:5173` i browseren.

## Build

```bash
npm run build
npm run preview
```

## Data-opdatering

Når nye månedsdata fra Jobindsats tilføjes:

```bash
# I mappen ovenfor
python export_dashboard_data.py
cp dashboard_data/*.json dashboard/src/data/
cd dashboard && npm run build
```

## Nøgletal (april 2026)

- **DiD-estimat:** +38,85 indekspoint (SE = 3,19, p < 0.001)
- **ITS niveauspring:** +2.114 personer (p < 0.001)
- **Supplerende beløbsordning:** 2.931 personer (januar 2026, ordningen eksisterede ikke før reformen)
- **Samlet vækst, behandlingsgruppe:** +25,2 % (12m post- vs. 12m pre-reform)

## Kontrolgruppe

EU/EØS-borgere med lønarbejde eller selvstændig erhverv under opholdsbekendtgørelsen. Gruppen er uafhængig af beløbsreformens parametre, men er underlagt samme makroøkonomiske forhold — derfor en egnet kontrafaktual.
