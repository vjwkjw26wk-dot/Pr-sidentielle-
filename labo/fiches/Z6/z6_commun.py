"""Mandat Z6 (14 déc. 2026) — traductions RÉVISÉES des déplacements de u* (copies ; aucune modification du modèle).
Contributions (pt de u*, niveau permanent) et justification : DOSSIER_Z6.md §2.
Coût du travail (cotisations employeurs) : 0,018 à 0,029 pt de u* par Md€ (CICE : 100 000 à 160 000 emplois pour 18 Md€,
France Stratégie 2020, population active ≈ 30,6 M), central 0,024 ; borne haute = traitement actuel (WS, Σ/β, 0,048).
SMIC : effet de composition seul (élasticité 0,3 / 0,6 / 1,0, Kramarz-Philippon) ; cible WS du SMIC retirée (même canal :
le salaire des smicards est fixé par la loi, la courbe de salaire ne s'y applique pas).
Assurance chômage : EFFET_AC 0 / 0,063 / 0,13 par 10 % (Le Barbanchon, Rathelot, Roulet 2019).
H11 (Philippe) : part des exonérations de cotisations dans les aides aux entreprises au sens large (73,8 / 211 Md€, Sénat 2025)
⇒ 17,5 Md€ de hausse du coût du travail en central ; basse : 0 (aides hors cotisations) ; haute : 25 Md€ au traitement actuel.
RSA (Philippe) : aucun effet structurel retenu en central (part de reprises d'emploi [H], sans éviction) ; alternative −0,28.
Le Pen : composition de la population active (immigration) sortie de u* ; TVA dans le coin [NV] en borne basse."""
import copy
import numpy as np, pandas as pd
import m31_marche_travail as M31
PAR_MD_ACTUEL = 0.0097304 / 0.018288146 / 11.0           # 0,0484 pt par Md€ (traitement WS actuel)
PAR_MD = {"basse": 0.018, "centrale": 0.024, "haute": PAR_MD_ACTUEL}
REVISION = {
    "melenchon": {"basse": dict(comp=0.3 / 0.6, ws=0.0, coin=0.0, ac=0.0),
                  "centrale": dict(comp=1.0, ws=0.0, coin=PAR_MD["centrale"] / PAR_MD_ACTUEL, ac=1.0),
                  "haute": dict(comp=1.0 / 0.6, ws=0.0, coin=1.0, ac=0.13 / 0.063)},
    "philippe": {"basse": dict(coin=0.0, ub=1.0),
                 "centrale": dict(coin=(50 * 73.8 / 211) * PAR_MD["centrale"] / (25 * PAR_MD_ACTUEL), ub=0.0),
                 "haute": dict(coin=1.0, ub=0.0)},
    "le_pen": {"basse": dict(ub=1.0, tva=-0.2), "centrale": dict(ub=0.0), "haute": dict(ub=0.0)}}
# « zero » : aucun déplacement de u* (sert à isoler la contribution de u*, pas une hypothèse publiée)
REVISION["melenchon"]["zero"] = dict(comp=0.0, ws=0.0, coin=0.0, ac=0.0)
REVISION["philippe"]["zero"] = dict(coin=0.0, ub=0.0)
REVISION["le_pen"]["zero"] = dict(ub=0.0)
def composition_smic(tr):
    hausse = next(c[1] for c in tr["curseurs"] if c[0] == "smic")
    dsm = M31.smic(hausse / 100, "centrale", None)
    mode, cs = tr["ecarts"]["chomage_structurel"]; d0 = int(min(cs[cs.abs() > 1e-9].index))
    return pd.Series({a: (dsm["composition_pt"] * min(1.0, (a - d0 + 1) / M31.MONTEE_COMPOSITION) if a >= d0 else 0.0) for a in cs.index})
def reviser(p, niveau, t0):
    f = REVISION[p][niveau]; t = copy.deepcopy(t0); ec = t["ecarts"]
    if "niveaux" in ec:
        mode, niv = ec["niveaux"]; niv = dict(niv)
        if "coin" in f and "coin_socio_fiscal" in niv:
            niv["coin_socio_fiscal"] *= f["coin"]
        if "ws" in f and "smic_ws" in niv:
            niv["smic_ws"] *= f["ws"]
        ec["niveaux"] = (mode, niv)
    if "chomage_structurel" in ec:
        mode, cs = ec["chomage_structurel"]
        if "comp" in f:                         # Mélenchon : cs = composition du SMIC + assurance chômage
            comp = composition_smic(t0); ac = cs - comp
            cs = f["comp"] * comp + f.get("ac", 1.0) * ac
        if "ub" in f:
            cs = cs * f["ub"]
        if "tva" in f:
            cs = cs + pd.Series({a: (f["tva"] if a >= 2028 else 0.0) for a in cs.index})
        ec["chomage_structurel"] = (mode, cs)
    return t
def us(x):
    pa = x.emploi / (1 - x.chomage / 100); return 100 * (1 - x.emploi_structurel / pa)
def indicateurs(a, b, t):
    return {"du_star": us(a)[t] - us(b)[t], "dette_pt": a.dette_pib[t] - b.dette_pib[t], "PIB_reel_%": 100 * np.log(a.pib[t] / b.pib[t]),
            "PIB_nominal_%": 100 * np.log(a.pib_nominal[t] / b.pib_nominal[t]), "emploi_k": a.emploi[t] - b.emploi[t], "chomage_pt": a.chomage[t] - b.chomage[t],
            "prix_%": 100 * np.log(a.pc[t] / b.pc[t]), "salaire_reel_%": 100 * np.log(a.salaire[t] / a.pc[t] / (b.salaire[t] / b.pc[t])),
            "conso_%": 100 * np.log((a.c[t] + a.conso_fermeture[t]) / (b.c[t] + b.conso_fermeture[t])), "epargne_pt": a.taux_epargne[t] - b.taux_epargne[t],
            "solde_pt": a.solde_pib[t] - b.solde_pib[t], "Zdev_%PIB": 100 * (a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib[t]}
