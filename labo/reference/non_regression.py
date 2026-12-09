"""Lot 0 — empreinte numérique de non-régression.

Calcule un jeu fixe de trajectoires (référence R2 figé et quatre chocs du banc, configuration p5) et les enregistre
dans `labo/reference/non_regression_<etiquette>.json` (valeurs complètes à 17 chiffres). `comparer` relit un fichier et
renvoie l'écart maximal, absolu et relatif, par indicateur. Le test `tests/test_non_regression.py` échoue si une
modification du code change ces trajectoires au-delà de 1e-9 en relatif, sauf si l'empreinte est régénérée et le
changement documenté (journal du lot, registre des lacunes).

Usage : python3 labo/reference/non_regression.py generer <etiquette> [configuration]
        python3 labo/reference/non_regression.py comparer <etiquette> [configuration]
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / "src"), str(R / "tests")]

import pandas as pd  # noqa: E402

COLS = ("pib", "pib_nominal", "pc", "emploi", "chomage", "salaire", "rdb", "solde_pib", "dette_pib", "interets", "recettes", "depenses")
ANNEES = (2023, 2026, 2028, 2031, 2036, 2041, 2046, 2047)


def _chocs():
    import m23_regimes as G
    from v402_sensibilites import prod, inflation  # noqa: F401  (chocs d'environnement documentés en V4)
    return {
        "productivite_+0.1pt": prod(0.001),
        "inflation_mondiale_+1pt": inflation(0.01),
        "conso_publique_+0.5pt": lambda mod, ex: setattr(ex, "conso_publique", ex.conso_publique * pd.Series(
            {t: (1.0 + (0.02 if t >= 2028 else 0.0)) for t in ex.conso_publique.index})),
    }


def calculer(conf="p5"):
    sys.path.insert(0, str(R / "labo/fiches/V4"))
    import m23_regimes as G
    t0 = time.time()
    env = G.Environnement.charger(conf, "part_constante")
    t_env = time.time() - t0
    reg = G.regime("R2")
    t1 = time.time()
    ref = G.simuler(env, reg)
    t_sim = time.time() - t1
    b = ref["trajectoire"]
    out = {"configuration": conf, "empreinte_environnement": env.empreinte(), "pandas": pd.__version__,
           "temps_s": {"environnement": round(t_env, 1), "simulation": round(t_sim, 2)},
           "trajectoires": {"reference": {c: {str(a): float(b[c][a]) for a in ANNEES if a in b.index} for c in COLS if c in b}}}
    for nom, f in _chocs().items():
        a = G.simuler(env, reg, G.Programme(nom, f, nom), effort_impose=ref["effort"], ref_traj=b)["trajectoire"]
        out["trajectoires"][nom] = {c: {str(y): float(a[c][y]) for y in ANNEES if y in a.index} for c in COLS if c in a}
    return out


def chemin(etiquette):
    return R / "labo" / "reference" / f"non_regression_{etiquette}.json"


def comparer(fichier, actuel=None, conf="p5"):
    ref = json.loads(pathlib.Path(fichier).read_text())
    actuel = actuel or calculer(ref.get("configuration", conf))
    ecarts = {}
    for scen, cols in ref["trajectoires"].items():
        for c, vals in cols.items():
            for a, v in vals.items():
                w = actuel["trajectoires"][scen][c][a]
                ecarts[(scen, c, a)] = (abs(w - v), abs(w - v) / max(abs(v), 1e-12))
    pire = max(ecarts.items(), key=lambda kv: kv[1][1])
    return {"ecart_relatif_max": pire[1][1], "ou": list(pire[0]), "n": len(ecarts), "actuel": actuel}


if __name__ == "__main__":
    action, etiquette = sys.argv[1], sys.argv[2]
    conf = sys.argv[3] if len(sys.argv) > 3 else "p5"
    if action == "generer":
        o = calculer(conf)
        chemin(etiquette).write_text(json.dumps(o, indent=1, ensure_ascii=False))
        print("écrit", chemin(etiquette), o["temps_s"])
    else:
        r = comparer(chemin(etiquette), conf=conf)
        print({k: v for k, v in r.items() if k != "actuel"})
