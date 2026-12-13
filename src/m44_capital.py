"""M44 — Capital productif endogène : capital public, capital de R&D, capital humain (lot 2, L2-F1, 13 déc. 2026).

Mécanisme « capital_v1 » de M8 (crochet de fin d'année). Les stocks sont accumulés par le moteur à partir des flux
simulés, dans la référence comme dans les variantes ; l'écart de productivité des branches marchandes entre variante et
référence est déduit des écarts de stocks et injecté dans `Exogenes.productivite` (écart de croissance de la
productivité par tête, points de log par an) de l'année suivante. Il agit donc, par le moteur existant, sur la
production potentielle, l'emploi (contenu en emploi de la production), les salaires (cible w = pva · prod), les prix, les
capacités et, par le PIB, sur les recettes publiques.

Remplace les montants forfaitaires de la traduction pour l'investissement public (`simulateur/executer.py`,
élasticité appliquée à un stock en euros de 2025) : la part forfaitaire est retirée lors de l'application du programme
(m25), sans double compte.

1. Capital public (KG). Flux : FBCF des APU = base 2025 (4,3 % du PIB [D, Eurostat gov_10a_main P51G 2023-2025]) ×
   croissance de référence des « autres investissements » + investissement public des mesures (pt du PIB 2025) −
   coupes d'investissement imposées par une règle budgétaire (instrument « investissement_public » de M23).
   Distinction courant / investissement : seule la FBCF entre au stock (dépenses de fonctionnement exclues).
   Délai de mise en service L_G = 2 ans [H, 1-4] ; dépréciation 4 %/an [D, Insee, CCF des APU / stock net] ;
   stock initial 55 % du PIB [D]. Rendement : élasticité de la production au stock 0,08 [L, Bom et Ligthart 2014,
   méta-analyse ; 0,12 pour les infrastructures]. Congestion : l'effet porte sur KG rapporté au PIB^c (c = 0 central
   [L, élasticité au stock] ; c = 1 en variante : un capital public qui ne croît pas avec l'activité s'encombre).
2. Capital de R&D (KR). Flux : R&D des entreprises = intensité 1,45 % de la valeur ajoutée [D, MESR 2023 : DIRDE
   ≈ 1,45 % du PIB] × PIB de l'année + R&D additionnelle des mesures ; donc endogène à l'activité (une économie
   déprimée investit moins en R&D). Délai 2 ans [L, Guellec et van Pottelsberghe 2004] ; dépréciation 15 %/an [L,
   convention OCDE/BEA] ; élasticité de la PGF au stock 0,04 [L, central de la traduction ; fourchette 0,02-0,08].
   Diffusion : le stock étranger n'est pas modélisé (effet de diffusion internationale exclu, hypothèse prudente).
3. Capital humain éducatif (KE). Flux : dépenses publiques d'enseignement = 18,8 % de la consommation publique en
   volume [D, Insee CND 2023 : 128 / 682 Md€] (une baisse de consommation publique imposée par une règle ou un
   programme touche l'enseignement à sa part). Stock : cumul des dépenses par génération scolarisée, renouvelé au
   rythme des entrées sur le marché du travail (1/40 par an [A]) ; délai entre scolarisation et productivité
   L_E = 10 ans [H] ; élasticité de la productivité au stock 0,3 [L, transposition de Jackson, Johnson et Persico
   2016 : +10 % de dépense par élève sur la scolarité → +7 % de salaire à l'âge adulte, avec part causale 0,8 de M36 et
   effet sur la seule fraction des actifs concernés ; H sur la transposition à la France]. Effet faible avant 2047
   par construction (délai et renouvellement).
"""
from __future__ import annotations

import numpy as np

import m8_modele as M8

PARAMS = {
    "fbcf_apu_pib": 0.043, "kg_pib": 0.55, "delta_g": 0.04, "delai_g": 2, "elast_g": 0.08, "congestion": 0.0,
    "intensite_rd": 0.0145, "kr_pib": None, "delta_r": 0.15, "delai_r": 2, "elast_r": 0.04,
    "part_enseignement": 0.188, "delta_e": 1 / 40, "delai_e": 10, "elast_e": 0.3,
    "annee_depart": 2025,
}
PARAMS_DEFAUT = dict(PARAMS)


def _st(A):
    return A.setdefault("_capital", {})


def _fin_annee(_, ctx):
    t, A, ex = ctx["t"], ctx["A"], ctx["ex"]
    p = PARAMS
    t0 = p["annee_depart"]
    m, B = ctx["m"], ctx["self"].B
    st = _st(A)
    if t < t0:
        return None
    # PIB en volume (M€ de base) et nominal (M€ courants) de l'année
    sf, H, BR, q_br = ctx["self"], ctx["H"], ctx["BR"], ctx["q_br"]
    pv = ((sum(q_br.values()) / sum(H[b]["q"][B] for b in BR) * sf._facteur_va_seniors(ex, t, A)
           * sum(sf.va_br0[b] for b in BR) + ctx["q_nm"]) / sum(sf.va_br0.values()))
    y_vol = float(pv) * float(m.pib[B])
    y_nom = float(A["pib_nom_idx"][t]) * float(m.pib_cp[B])
    defl = y_nom / y_vol
    ai = ex.autres_investissements
    R = (getattr(ex, "flux_routage", None) or {}).get("ratio_ai", {})
    g_ai = float(ai[t]) / float(ai[t0]) / float(R.get(t, 1.0)) if (t in ai.index and t0 in ai.index) else 1.0
    if t == t0:
        st["y0_vol"] = y_vol
    y0 = st.get("y0_vol", y_vol)
    sup = getattr(ex, "fbcf_apu_pib_supplement", None)
    i_g = y0 * (p["fbcf_apu_pib"] * g_ai + (float(sup.get(t, 0.0)) / 100 if sup is not None else 0.0)) \
        - float((getattr(ex, "coupe_investissement_public", None) or {}).get(t, 0.0))
    i_r = p["intensite_rd"] * y_vol + float((getattr(ex, "rd_additionnelle", None) or {}).get(t, 0.0))
    g_cons = float(ex.conso_publique[t]) if t in ex.conso_publique.index else float(ex.conso_publique.iloc[-1])
    e_ens = p["part_enseignement"] * g_cons
    prev = st.get(t - 1)
    if prev is None:   # année de départ : stocks à l'état stationnaire relatif
        kg = p["kg_pib"] * y_vol
        kr = i_r / (p["delta_r"] + 0.012)
        ke = e_ens / p["delta_e"]
        flux = {"i_g": [i_g] * 10, "i_r": [i_r] * 10, "e": [e_ens] * 20}
    else:
        flux = {k: (v + [x])[-20:] for (k, v), x in zip(prev["flux"].items(), (i_g, i_r, e_ens))}
        kg = (1 - p["delta_g"]) * prev["kg"] + flux["i_g"][-1 - p["delai_g"]]
        kr = (1 - p["delta_r"]) * prev["kr"] + flux["i_r"][-1 - p["delai_r"]]
        ke = (1 - p["delta_e"]) * prev["ke"] + flux["e"][-1]
    rec = {"kg": kg, "kr": kr, "ke": ke, "y": y_vol, "flux": flux, "i_g": i_g, "i_r": i_r, "e": e_ens, "defl": defl}
    st[t] = rec
    # écart de niveau de productivité à la référence (variantes seulement)
    ref = getattr(ex, "capital_reference", None)
    if ref and t in ref:
        r = ref[t]
        te = t - p["delai_e"]
        lv = (p["elast_g"] * (np.log(kg / r["kg"]) - p["congestion"] * np.log(y_vol / r["y"]))
              + p["elast_r"] * np.log(kr / r["kr"])
              + (p["elast_e"] * np.log(st[te]["ke"] / ref[te]["ke"]) if (te in st and te in ref) else 0.0))
        rec["niveau_productivite"] = lv
        dl = lv - st.get(t - 1, {}).get("niveau_productivite", 0.0)
        pr = ex.productivite
        if pr is not None and (t + 1) in pr.index:
            pr = pr.copy(); pr[t + 1] = float(pr[t + 1]) + dl
        else:
            import pandas as pd
            base = pr if pr is not None else pd.Series(dtype=float)
            pr = pd.concat([base, pd.Series({t + 1: dl})]).groupby(level=0).sum()
        ex.productivite = pr
    return None


def sorties(A, t):
    """Colonnes de sortie de l'année t (M8)."""
    r = _st(A).get(t)
    if not r:
        return {}
    return {"stock_capital_public": r["kg"], "stock_rd": r["kr"], "stock_enseignement": r["ke"],
            "fbcf_publique_vol": r["i_g"], "rd_vol": r["i_r"], "y_vol_capital": r["y"],
            "productivite_capital_niveau": r.get("niveau_productivite", 0.0)}


M8.MECANISMES["capital_v1"] = {"fin_annee": _fin_annee}
