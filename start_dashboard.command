#!/bin/bash
# =============================================================
# Beløbsreform-dashboard — start-script
# =============================================================
# Dobbeltklik for at starte dashboardet.
# Scriptet tjekker for platform-mismatch (hvis afhængigheder er
# blevet installeret på en anden maskine), installerer ved behov,
# og starter Vite dev-server med automatisk åbning af browser.
# =============================================================
set -e
cd "$(dirname "$0")/dashboard" || { echo "Kan ikke finde dashboard/ mappen"; exit 1; }

# På Apple Silicon kræver rollup en platform-specifik binær.
# Hvis node_modules blev installeret på Linux (fx via en sandbox),
# mangler denne — så rydder vi op og geninstallerer.
NEEDS_INSTALL=0
if [ ! -d node_modules ]; then
    NEEDS_INSTALL=1
elif [ ! -f node_modules/@rollup/rollup-darwin-arm64/rollup.darwin-arm64.node ] && \
     [ ! -f node_modules/@rollup/rollup-darwin-x64/rollup.darwin-x64.node ]; then
    echo "Platform-mismatch i node_modules (mangler rollup-binær til macOS) — rydder op…"
    rm -rf node_modules package-lock.json
    NEEDS_INSTALL=1
fi

if [ "$NEEDS_INSTALL" = "1" ]; then
    echo "Installerer dependencies… (tager ~30 sekunder første gang)"
    npm install
    echo
fi

echo "=============================================================="
echo "  Starter Vite dev-server"
echo "  Browseren åbner automatisk på http://localhost:5173"
echo "  Tryk Ctrl+C i dette vindue for at stoppe serveren"
echo "=============================================================="
echo
exec npm run dev -- --open
