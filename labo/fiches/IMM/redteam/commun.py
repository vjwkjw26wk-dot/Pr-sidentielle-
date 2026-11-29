"""Outils communs aux tests de falsification de m29 (red team, 29/11/2026).

Aucun appel au modèle bouclé M8 ni à un environnement calibré : seules les fonctions autonomes de m29 sont
exécutées. Pour examiner l'arithmétique de transmission (`programme(...).appliquer`), on utilise un environnement
et un modèle **factices** (séries plates, sans calibration) : cela teste le code de m29, pas M8.
"""
import pathlib
import sys
from types import SimpleNamespace

import numpy as np
import pandas as pd

RACINE = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RACINE / "src"))
import m29_migrations as M  # noqa: E402

ANS = range(2026, 2048)
_CACHE = {}


def res(sc, annees=ANS):
    """resultats(sc) mis en cache (≈ 5-10 s par appel)."""
    k = (sc.nom, tuple(annees))
    if k not in _CACHE:
        _CACHE[k] = M.resultats(sc, annees)
    return _CACHE[k]


def proportionnel(total, debut=2028):
    """Écart d'entrées réparti comme les entrées 2024 (milliers par an)."""
    return {m: {"delta": total * M.PARTS_MOTIF[m], "debut": debut} for m in M.MOTIFS}


def env_factice(pa=31_000.0, u=7.0, B=2022, fin=2047, g_part=640_000.0):
    """Environnement et modèle factices : population active plate, chômage structurel constant, PIB nominal
    croissant de 3 %/an, PIB en volume de 1 %/an, consommation publique (indice) = 100. Unités : milliers, M€."""
    ans = list(range(B - 3, fin + 1))
    idx = pd.Index(ans)
    pibn = pd.Series([2_600_000.0 * 1.03 ** (t - B) for t in ans], index=idx)
    pib = pd.Series([2_600_000.0 * 1.01 ** (t - B) for t in ans], index=idx)
    env = SimpleNamespace(annees=list(range(B + 1, fin + 1)),
                          reference=pd.DataFrame({"pib_nominal": pibn, "pib": pib}))
    P = ["p1"]
    T = SimpleNamespace(Fd=pd.DataFrame({"P3_S13": [g_part], "P3_S15": [0.0]}, index=P),
                        Fm=pd.DataFrame({"P3_S13": [0.0], "P3_S15": [0.0]}, index=P))
    mod = SimpleNamespace(T=T, P=P, B=B)

    def ex():
        return SimpleNamespace(population_active=pd.Series(pa, index=idx),
                               chomage_structurel=pd.Series(u, index=idx),
                               productivite=None,
                               conso_publique=pd.Series(100.0, index=idx),
                               ajust_prestations=None)
    return env, mod, ex


def transmettre(sc, **kw):
    """Applique programme(sc).appliquer sur des exogènes factices ; renvoie les exogènes modifiés."""
    env, mod, mk = env_factice(**kw)
    ex = mk()
    prog = M.programme(sc, env)
    prog.appliquer(mod, ex)
    return ex
