#!/bin/bash
# =============================================================
# Udgiv dashboardet til GitHub Pages.
# Kør denne hver gang du har ændret dashboardet og vil genudgive.
# Forudsætter at 01_opsaet_github.command er kørt én gang først.
# =============================================================
set -e
cd "$(dirname "$0")/dashboard"

echo "=============================================================="
echo "  Udgiver dashboard til GitHub Pages"
echo "=============================================================="
echo

# Sørg for at node_modules er frisk (platform-tjek fra start_dashboard.command)
NEEDS_INSTALL=0
if [ ! -d node_modules ]; then
    NEEDS_INSTALL=1
elif [ ! -f node_modules/@rollup/rollup-darwin-arm64/rollup.darwin-arm64.node ] && \
     [ ! -f node_modules/@rollup/rollup-darwin-x64/rollup.darwin-x64.node ]; then
    echo "Platform-mismatch i node_modules — rydder op…"
    rm -rf node_modules package-lock.json
    NEEDS_INSTALL=1
fi

if [ "$NEEDS_INSTALL" = "1" ]; then
    echo "==> Installerer dependencies…"
    npm install
    echo
fi

# Byg produktionsversion
echo "==> Bygger dashboard…"
npm run build
echo

# Udgiv til gh-pages branch
echo "==> Udgiver til GitHub Pages…"
npm run deploy
echo

echo "=============================================================="
echo "  ✓ Dashboard er udgivet!"
echo "=============================================================="
echo
echo "Dit dashboard ligger nu på:"
echo "   https://mrlahey67.github.io/beloebsreform-dashboard/"
echo
echo "Bemærk: det kan tage 1-2 minutter før GitHub har deployet den"
echo "nye version. Tryk cmd+shift+R i browseren for at tvinge genindlæsning."
echo
echo "Tryk på en tast for at lukke dette vindue..."
read -n 1 -s
