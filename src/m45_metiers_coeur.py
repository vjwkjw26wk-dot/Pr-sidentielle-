"""M45 — Inadéquations par métier → chômage structurel (lot 3, 13 déc. 2026).

Relie M37 (métiers, hors cœur) au cœur M8 par le crochet « decalage_ustar » (mécanisme « metiers_v1 »).
Spécification (labo/fiches/L3/NOTE_calibrage_lot3.md, parametres_lot3.yaml) :
    u*_t = u*_cœur,t + clip(κ_eff · 100 · (I_t − I_ref,t), −0,5 ; +0,5)   (points de chômage)
I_t : indice d'inadéquation de Şahin, Song, Topa et Violante (2014, α = 0,5) calculé par M37 sur les flux de la
trajectoire (postes à pourvoir par domaine de métier contre débutants, immigrés récents en emploi et reconversions) ;
I_ref,t : même indice sur la trajectoire de référence. κ_eff = 0,035 [H] (κ = 0,07 [L, Şahin et al.] × report
ω = 0,5 [H]), fourchette 0,0125-0,15. Neutre sur la référence par construction.

Exécution en deux passes : (1) simulation de la variante ; (2) calcul de I sur l'emploi par branche simulé
(`m37.emploi_branches_depuis_modele`), écart à la référence, injection dans `Exogenes.ustar_ajout` et nouvelle
simulation. Les leviers du lot 3 (apprentissage, reconversions, immigration ciblée) entrent par M37 dans I.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import m8_modele as M8

PARAMS = {"kappa_eff": 0.035, "borne": 0.5, "alpha": 0.5, "source_sortie": "m36"}


def decalage_ustar(d, ctx):
    a = getattr(ctx["ex"], "ustar_ajout", None)
    return d + float(a.get(ctx["t"], 0.0)) if a else d


M8.MECANISMES["metiers_v1"] = {"decalage_ustar": decalage_ustar}


def indice(eb: pd.DataFrame, **kw) -> pd.Series:
    """Indice I_S par année sur l'emploi par branche eb (format m37.emploi_branches)."""
    import m37_metiers as C
    p = C.projeter(eb=eb, source_sortie=PARAMS["source_sortie"], **kw)
    out = {}
    for t, x in p["par_domaine"].groupby("annee"):
        x = x[x.domaine != "ZZ"]
        dem = x.postes.clip(lower=0).values
        off = x[["debutants", "immigres", "reconversions"]].sum(axis=1).clip(lower=0).values
        if dem.sum() > 0 and off.sum() > 0:
            pd_, sd = dem / dem.sum(), off / off.sum()
            out[int(t)] = 1 - float(np.sum(pd_ ** PARAMS["alpha"] * sd ** (1 - PARAMS["alpha"])))
    s = pd.Series(out).sort_index()
    return s.rolling(3, center=True, min_periods=1).mean()


def ajout_ustar(i_var: pd.Series, i_ref: pd.Series) -> dict:
    d = (PARAMS["kappa_eff"] * 100 * (i_var - i_ref)).clip(-PARAMS["borne"], PARAMS["borne"])
    return {int(t): float(v) for t, v in d.dropna().items() if t >= 2027}
