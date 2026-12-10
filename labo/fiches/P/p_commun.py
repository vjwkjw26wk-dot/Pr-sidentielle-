"""Chantier P (pensions, lacune L1-09) — outils communs.

M9 isolé avec les trajectoires de prix et de salaires de la référence p10 (cache disque de m8_reference), et
décomposition démographique et financière de la masse des pensions de droit direct par cellule (sexe, âge, génération).
"""
from __future__ import annotations

import contextlib
import pathlib
import sys

import numpy as np
import pandas as pd

RACINE = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RACINE / "src")]
import m9_retraites as M9  # noqa: E402

OUT = pathlib.Path(__file__).parent / "resultats"
OUT.mkdir(exist_ok=True)

# Projections du COR, rapport annuel de juin 2026, tableau 2.1 (euros constants, % par an) [D, publication]
COR_2026 = {"2025-2030": {"depenses": 0.9, "retraites": 0.5, "pension_moyenne": 0.5},
            "2030-2045": {"depenses": 0.9, "retraites": 0.8, "pension_moyenne": 0.1}}


def environnement_p10():
    import m23_regimes as G
    env = G.Environnement.charger("p10", "part_constante")
    return env


def trajectoires(env, pens):
    return M9.trajectoires_m8(pens, env.reference, env.mod.macro.p_c[env.mod.B], env.mod.B)


@contextlib.contextmanager
def options(**kw):
    """Fixe temporairement des options de M9 (noms de variables du module)."""
    anc = {k: getattr(M9, k) for k in kw}
    try:
        for k, v in kw.items():
            setattr(M9, k, v)
        yield
    finally:
        for k, v in anc.items():
            setattr(M9, k, v)


def _pension_cellule(P, x, t, sx, regle, salaires, prix):
    """Pension annuelle (€) d'un retraité de la cellule (âge x, année t, sexe sx) : méthode de M9 si elle existe."""
    if hasattr(P, "pension_cellule"):
        return P.pension_cellule(x, t, sx, regle, salaires=salaires, prix=prix)
    g = t - x - 1
    tl = min(int(round(g + M9.aod(g, regle))), t)
    sal = P._salaire_reference(tl, salaires, prix)
    pp = (lambda a: prix.get(a, P._prix(a)))
    if M9.PART_REGIMES_POINTS and tl > M9.ANNEE_REGLES_POINTS:
        sal_p = P._salaire_reference(M9.ANNEE_REGLES_POINTS, salaires, prix) * pp(tl) / pp(M9.ANNEE_REGLES_POINTS)
        sal = (1 - M9.PART_REGIMES_POINTS) * sal + M9.PART_REGIMES_POINTS * sal_p
    return P.nu * sal * pp(t - 1) / pp(tl - 1)


def cellules(P, t, prix, salaires, regle="actuelle"):
    """Tableau (sexe, âge, génération, population, part retraitée, retraités, pension annuelle €) de l'année t,
    calculé exactement comme Pensions.masse (mêmes options)."""
    rows = []
    for sx in ("F", "M"):
        for x in range(50, 106):
            pop = float(P.pop[sx][t].get(x, 0.0))
            r = P.part_retraitee(x, t, sx, regle)
            g = t - x - 1
            pens = _pension_cellule(P, x, t, sx, regle, salaires, prix) if r > 0 and pop > 0 else 0.0
            rows.append(dict(sexe=sx, age=x, generation=g, pop=pop, rho=r, retraites=pop * max(r, 0), pension=pens))
    return pd.DataFrame(rows)


def flux(P, t, prix, salaires, regle="actuelle"):
    """Entrées (nouveaux retraités), sorties (décès et migrations nets des retraités) et pensions moyennes associées
    entre t−1 et t, en suivant chaque génération (âge x−1 en t−1 → x en t)."""
    a = cellules(P, t - 1, prix, salaires, regle).set_index(["sexe", "generation"])
    b = cellules(P, t, prix, salaires, regle).set_index(["sexe", "generation"])
    j = b.join(a, rsuffix="_0", how="outer").fillna(0.0)
    entrees = (j["pop"] * (j.rho - j.rho_0).clip(lower=0)).sum()
    sorties = (j.rho_0.clip(lower=0) * (j.pop_0 - j["pop"])).sum()     # > 0 : décès nets des entrées migratoires
    pe = (j["pop"] * (j.rho - j.rho_0).clip(lower=0) * j.pension).sum() / max(entrees, 1)
    ps = (j.rho_0.clip(lower=0) * (j.pop_0 - j["pop"]) * j.pension_0).sum() / max(sorties, 1)
    stock0 = (a.retraites * a.pension).sum() / a.retraites.sum()
    stock1 = (b.retraites * b.pension).sum() / b.retraites.sum()
    return dict(annee=t, entrees=entrees, sorties=sorties, retraites=b.retraites.sum(), pension_entrants=pe,
                pension_sortants=ps, pension_moyenne=stock1, pension_moyenne_0=stock0)


def serie(P, prix, salaires, annees, regle="actuelle"):
    """Retraités (milliers), masse (M€ courants), masse réelle (M€ aux prix de 2025, déflatée par l'indice de
    revalorisation de M9) et pension moyenne réelle (€ de 2025)."""
    out = {}
    for t in annees:
        nb, ma = P.masse(t, regle, salaires=salaires, prix=prix)
        d = prix[t] / prix[2025]
        out[t] = dict(retraites=nb / 1e3, masse=ma / 1e6, masse_reelle=ma / 1e6 / d, pension_reelle=ma / nb / d)
    return pd.DataFrame(out).T


def taux(s, a, b):
    return 100 * np.log(s[b] / s[a]) / (b - a)
