#!/bin/bash
# =============================================================
# Fuld opdatering: kør Python-pipeline med ny Jobindsats-eksport,
# kopier opdaterede JSON-filer ind i dashboardet, byg og udgiv.
# Brug denne når du har hentet nye månedsdata fra Jobindsats.dk.
# =============================================================
set -e
cd "$(dirname "$0")"

echo "=============================================================="
echo "  Opdaterer data og genudgiver dashboard"
echo "=============================================================="
echo

# 1) Kør Python-pipeline
echo "==> Kører export_dashboard_data.py…"
if command -v python3 &>/dev/null; then
    python3 export_dashboard_data.py
else
    echo "FEJL: python3 ikke fundet. Installer via brew install python eller fra python.org"
    exit 1
fi
echo

# 2) Kopier opdaterede JSON-filer
echo "==> Kopierer JSON-filer til dashboardet…"
cp dashboard_data/tidsserie.json       dashboard/src/data/
cp dashboard_data/sammensaetning.json  dashboard/src/data/
cp dashboard_data/did_indeks.json      dashboard/src/data/
cp dashboard_data/regression_results.json dashboard/src/data/
cp dashboard_data/nogletal.json        dashboard/src/data/
echo

# 3) Commit data-opdateringen lokalt
if [ -d .git ]; then
    echo "==> Committer data-opdateringen…"
    git add dashboard/src/data/*.json dashboard_data/*.json 2>/dev/null || true
    if ! git diff --cached --quiet; then
        git commit -m "Data update $(date +%Y-%m)"
        git push origin main 2>/dev/null || echo "(Kunne ikke pushe til origin — ikke kritisk)"
    else
        echo "(Ingen ændringer i data)"
    fi
    echo
fi

# 4) Byg og udgiv via 02-scriptet
echo "==> Bygger og udgiver til GitHub Pages…"
cd dashboard
npm run build
npm run deploy
echo

echo "=============================================================="
echo "  ✓ Færdig!"
echo "=============================================================="
echo
echo "Dashboardet er opdateret med de nyeste data:"
echo "   https://mrlahey67.github.io/beloebsreform-dashboard/"
echo
echo "Tryk på en tast for at lukke dette vindue..."
read -n 1 -s
