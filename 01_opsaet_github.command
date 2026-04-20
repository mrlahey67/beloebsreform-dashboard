#!/bin/bash
# =============================================================
# Engangs-opsætning: forbind denne mappe med GitHub-repoet.
# Kør kun denne én gang, efter du har oprettet et tomt repo på
# github.com/new med navnet "beloebsreform-dashboard".
# =============================================================
set -e
cd "$(dirname "$0")"

REPO_URL="https://github.com/mrlahey67/beloebsreform-dashboard.git"

echo "=============================================================="
echo "  Opsætning af GitHub-udgivelse"
echo "=============================================================="
echo
echo "Forbinder denne mappe med:"
echo "   $REPO_URL"
echo

# Tjek at git er installeret
if ! command -v git &>/dev/null; then
    echo "FEJL: git er ikke installeret. Installer Xcode Command Line Tools:"
    echo "   xcode-select --install"
    exit 1
fi

# Init git hvis det ikke allerede er et repo
if [ ! -d .git ]; then
    echo "==> Initialiserer git..."
    git init -b main
    echo
fi

# Sørg for at gh-pages er installeret lokalt (første gang)
if [ ! -d dashboard/node_modules/gh-pages ]; then
    echo "==> Installerer gh-pages (deployment-værktøj)..."
    cd dashboard
    npm install
    cd ..
    echo
fi

# Tilføj remote (eller opdater hvis det allerede findes)
if git remote | grep -q '^origin$'; then
    echo "==> Opdaterer origin-remote..."
    git remote set-url origin "$REPO_URL"
else
    echo "==> Tilføjer origin-remote..."
    git remote add origin "$REPO_URL"
fi

# Stage alle filer (respekterer .gitignore)
echo "==> Stager filer..."
git add .

# Commit hvis der er ændringer
if ! git diff --cached --quiet; then
    git commit -m "Initial commit: policy evaluation dashboard"
    echo
    echo "==> Pusher til GitHub..."
    git push -u origin main
else
    echo "(Ingen nye ændringer at committe)"
fi

echo
echo "=============================================================="
echo "  ✓ Færdig!"
echo "=============================================================="
echo
echo "NÆSTE TRIN:"
echo "  1. Kør 02_udgiv_dashboard.command for at bygge og udgive"
echo "  2. Efter første udgivelse: gå til"
echo "     https://github.com/mrlahey67/beloebsreform-dashboard/settings/pages"
echo "     og under 'Source' vælg branch 'gh-pages' → / (root)."
echo
echo "Tryk på en tast for at lukke dette vindue..."
read -n 1 -s
