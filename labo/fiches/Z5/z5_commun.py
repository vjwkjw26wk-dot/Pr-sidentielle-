"""Mandat Z5 — traductions modifiées (en copie) pour les bornes de u* (dossier Z4, §4). Aucune modification du modèle.
Facteurs : composition du SMIC (élasticité 0,3 / 0,6 → ×0,5 / ×1), cible WS du SMIC (×0 : double compte retiré, ou ×1),
coin (×0,416 = 0,0183/0,044 : ordre de grandeur OCDE, Bassanini-Duval ; ×1 : actuel ; ×0 : H11 sans allègements),
RSA (part structurelle ×1 / ×0,5 / ×0), immigration (×1 / ×0), TVA dans le coin (−0,2 pt, Le Pen, borne basse [NV])."""
import copy
import numpy as np, pandas as pd
import m31_marche_travail as M31
F_COIN_OCDE = 0.018288146274586883 / 0.044
BORNES = {  # programme : niveau : facteurs
    "melenchon": {"basse": dict(comp=0.5, ws=0.0, coin=F_COIN_OCDE), "mediane": dict(comp=1.0, ws=0.0, coin=F_COIN_OCDE), "haute": dict()},
    "philippe": {"basse": dict(coin=0.0, ub=1.0), "mediane": dict(coin=F_COIN_OCDE, ub=0.5), "haute": dict(coin=1.0, ub=0.0)},
    "le_pen": {"basse": dict(ub=1.0, tva=-0.2), "mediane": dict(), "haute": dict(ub=0.0)}}
def composition_smic(tr):
    hausse = next(c[1] for c in tr["curseurs"] if c[0] == "smic")
    dsm = M31.smic(hausse / 100, "centrale", None)
    mode, cs = tr["ecarts"]["chomage_structurel"]; d0 = int(min(cs[cs.abs() > 1e-9].index))
    return pd.Series({a: (dsm["composition_pt"] * min(1.0, (a - d0 + 1) / M31.MONTEE_COMPOSITION) if a >= d0 else 0.0) for a in cs.index})
def borne(p, niveau, t0):
    f = BORNES[p][niveau]; t = copy.deepcopy(t0); ec = t["ecarts"]
    if not f:
        return t
    if "niveaux" in ec:
        mode, niv = ec["niveaux"]; niv = dict(niv)
        if "coin" in f and "coin_socio_fiscal" in niv:
            niv["coin_socio_fiscal"] = niv["coin_socio_fiscal"] * f["coin"]
        if "ws" in f and "smic_ws" in niv:
            niv["smic_ws"] = niv["smic_ws"] * f["ws"]
        ec["niveaux"] = (mode, niv)
    if "chomage_structurel" in ec:
        mode, cs = ec["chomage_structurel"]
        if "comp" in f:
            cs = cs - (1 - f["comp"]) * composition_smic(t0)
        if "ub" in f:
            cs = cs * f["ub"]
        if "tva" in f:
            cs = cs + pd.Series({a: (f["tva"] if a >= 2028 else 0.0) for a in cs.index})
        ec["chomage_structurel"] = (mode, cs)
    elif "tva" in f:
        idx = range(2015, 2061)
        ec["chomage_structurel"] = ("difference", pd.Series({a: (f["tva"] if a >= 2028 else 0.0) for a in idx}))
    return t
def us(x):
    pa = x.emploi / (1 - x.chomage / 100); return 100 * (1 - x.emploi_structurel / pa)
def indicateurs(a, b, t):
    return {"du_star": us(a)[t] - us(b)[t], "dette_pt": a.dette_pib[t] - b.dette_pib[t], "PIB_reel_%": 100 * np.log(a.pib[t] / b.pib[t]),
            "PIB_nominal_%": 100 * np.log(a.pib_nominal[t] / b.pib_nominal[t]), "emploi_k": a.emploi[t] - b.emploi[t], "chomage_pt": a.chomage[t] - b.chomage[t],
            "prix_%": 100 * np.log(a.pc[t] / b.pc[t]), "salaire_reel_%": 100 * np.log(a.salaire[t] / a.pc[t] / (b.salaire[t] / b.pc[t])),
            "conso_%": 100 * np.log((a.c[t] + a.conso_fermeture[t]) / (b.c[t] + b.conso_fermeture[t])), "epargne_pt": a.taux_epargne[t] - b.taux_epargne[t],
            "solde_pt": a.solde_pib[t] - b.solde_pib[t], "Zdev_%PIB": 100 * (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib[t]}
