#!/bin/sh
# Exécute tous les tests de falsification de m29 (m29 seul ; M8 non exécuté) et consigne les sorties.
cd "$(dirname "$0")"
{
  echo "# Sorties des tests red team m29 — $(date -Iseconds) — empreinte m29 : $(sha256sum ../../../../src/m29_migrations.py | cut -c1-16)"
  for f in rt*.py; do echo; echo "=== $f"; python3 "$f" 2>&1; done
} > resultats.txt
