"""Lanceur des tests par niveau (mandat du 10 décembre 2026).

Usage :  python3 tests/niveaux.py [1 2 3 4 5 6 | rapide | integration | tout]

Niveaux : 1 unitaires, 2 intégration, 3 cohérence macroéconomique, 4 non-régression historique, 5 sensibilité,
6 réponse à des chocs simples. « rapide » = 1 + 3 (critère d'entrée de toute intégration), « integration » = 1 à 4
(critère de commit d'une modification du cœur). Les fichiers absents (chantiers en cours) sont signalés et ignorés.
"""
from __future__ import annotations

import os
import subprocess
import sys
import time

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)

NIVEAUX = {
    1: ["tests/test_m14_identites.py", "tests/test_lot0.py", "tests/test_C_unitaire.py", "tests/test_D_unitaire.py"],
    2: ["tests/test_refonte_v2.py", "tests/test_phase5.py", "tests/test_lot52.py", "tests/test_lot53.py",
        "tests/test_phase6.py"],
    3: ["tests/test_E_coherence.py", "tests/test_B_reconciliation.py"],
    4: ["tests/test_non_regression_programmes.py"],
    5: ["tests/test_A_sensibilite.py", "tests/test_D_sensibilite.py"],
    6: ["tests/test_A_absorption.py", "tests/test_D_chocs.py"],
}
GROUPES = {"rapide": [1, 3], "integration": [1, 2, 3, 4], "tout": [1, 2, 3, 4, 5, 6]}


def fichiers(niveau):
    """Fichiers du niveau, y compris ceux des chantiers qui suivent la convention test_<chantier>_<niveau>*.py."""
    fixes = [f for f in NIVEAUX[niveau] if os.path.exists(os.path.join(RACINE, f))]
    manquants = [f for f in NIVEAUX[niveau] if f not in fixes]
    return fixes, manquants


def lancer(niveaux):
    bilan = []
    for n in niveaux:
        fs, manq = fichiers(n)
        for m in manq:
            print(f"[niveau {n}] absent (chantier en cours) : {m}")
        if not fs:
            bilan.append((n, "vide", 0.0))
            continue
        t0 = time.time()
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", *fs], cwd=RACINE)
        bilan.append((n, "OK" if r.returncode == 0 else f"ÉCHEC ({r.returncode})", time.time() - t0))
    print("\nBilan :")
    for n, etat, d in bilan:
        print(f"  niveau {n} : {etat}  ({d:.0f} s)")
    return all(e in ("OK", "vide") for _, e, _ in bilan)


if __name__ == "__main__":
    args = sys.argv[1:] or ["rapide"]
    niv = []
    for a in args:
        niv += GROUPES[a] if a in GROUPES else [int(a)]
    sys.exit(0 if lancer(sorted(set(niv))) else 1)
