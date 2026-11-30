"""M35 — Carrières individuelles et pensions (lacune V3-02), version 0.1.

La population de départ (recensement 2022) ne contient aucun historique de carrière, et les données individuelles de
carrière (EIC, EIR) ne sont pas ouvertes. Les carrières sont donc **imputées** de façon statistiquement défendable,
puis **prolongées** par la simulation (M33), et les pensions calculées par une formule de régime en annuités unifiée.

1. Imputation à l'année de base (personnes de 18 ans et plus non retraitées)
   - âge de début de validation a0 selon la catégorie sociale (cadres 21 ans, professions intermédiaires 19,5,
     employés, ouvriers, agriculteurs 17,5, artisans et commerçants 18 ; sans activité professionnelle 19), ± 2 ans
     (premiers emplois, apprentissage et petits boulots compris) [L : âge de fin d'études, Insee ; C : part des départs
     avec décote, DREES] ;
   - durée validée D = 4 × (âge − a0) × v, v = part des années validées, périodes assimilées comprises (hommes 1,00,
     femmes 0,95 ; × 0,8 pour une personne inactive en 2024 ; × 0,5 sans activité professionnelle), hétérogénéité
     individuelle ± 15 %, bornée à 1 [C : sur la
     part des liquidants au taux plein par la durée, DREES génération 1953 : 65 % des hommes, 56 % des femmes] ;
   - majoration de durée pour enfants (MDA) : 8 trimestres par enfant pour les mères ; nombre d'enfants tiré dans la
     distribution de la descendance finale (13 % sans enfant, 17 % un, 38 % deux, 32 % trois ou plus) [L : Insee] ; les
     femmes de moins de 35 ans : enfants présents dans le ménage, puis naissances simulées ;
   - salaire annuel moyen de référence (SAM, 25 meilleures années revalorisées) = 0,90 × dernier salaire [H].
2. Prolongation annuelle (après les transitions de M33)
   - emploi : 4 trimestres ; chômage : 4 trimestres la 1re année, 2 ensuite (chômage non indemnisé) ; inactivité :
     4 trimestres d'assurance vieillesse des parents au foyer pour une mère d'un enfant de moins de 3 ans, sinon 0 ;
     naissance : + 8 trimestres à la mère [D : règles du régime général, simplifiées] ;
   - SAM : revalorisé sur les prix ; une année meilleure que le SAM le relève de (salaire − SAM)/25.
3. Liquidation
   - âge d'ouverture des droits (AOD) et durée requise (Dreq) de la génération selon la règle du monde (M9 : réformes
     des programmes comprises) ; carrières longues (début avant 20 ans et durée requise atteinte) : dès AOD − 2 ;
   - une personne qui quitte l'activité avant de pouvoir liquider reste inactive jusqu'à l'AOD, puis liquide ; sans le
     taux plein, 70 % des inactifs liquident au taux plein au titre de l'inaptitude ou de l'ex-invalidité (sans décote),
     les autres avec décote [C : DREES, fiche 17] ;
   - pension = τ × SAM × min(1, D/Dreq) × (1 − 1,25 % × trimestres manquants + 1,25 % × trimestres de surcote),
     trimestres manquants plafonnés à 20 et annulés à 67 ans, surcote pour les trimestres au-delà de Dreq et de l'AOD
     [D : barèmes du régime général, appliqués à l'ensemble de la pension, H] ; plancher : 70 % de l'ASPA pour les
     personnes ayant validé des droits ;
   - choix du moment de la sortie d'activité après 55 ans : à effectifs d'actifs inchangés (alignement de M33), les
     sorties d'activité sont cinq fois plus probables pour une personne qui peut liquider au taux plein et cinq fois
     moins pour une personne qui ne peut pas encore liquider [C : part des départs avec décote, DREES] ;
   - τ est calé une fois pour toutes, sur la population de base, pour que la pension moyenne des liquidants égale 72 %
     de leur dernier salaire (taux de remplacement net médian de la DREES, déjà retenu par M33) : la masse des pensions
     de la v0.1 est conservée, seule sa répartition change.
Cibles de validation (DREES, Les retraités et les retraites, éd. 2025) : âge moyen de départ 62 ans 9 mois en 2023
(femmes 63 ans 1 mois, hommes 62 ans 4 mois) ; part des départs avec décote ≈ 11 %, avec surcote ≈ 15 % (génération
1953) ; pension des nouvelles retraitées inférieure de 28 % à celle des hommes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from m32_population_dynamique import uniforme

A0 = {"3": 21.0, "4": 19.5, "5": 17.5, "6": 17.5, "1": 17.5, "2": 18.0, "8": 19.0}
VALIDATION = {"H": 1.00, "F": 0.95}
DISPERSION = 0.15
ENFANTS = ((0, 0.13), (1, 0.17), (2, 0.38), (3, 0.32))
MDA_PAR_ENFANT = 8
KAPPA_SAM = 0.90
DECOTE_TRIM = 0.0125
SURCOTE_TRIM = 0.0125
MAX_DECOTE = 20
AAD = 67
FACTEUR_SORTIE = 5.0
P_INAPTE = 0.7           # inactif sans le taux plein à l'AOD : part liquidant au taux plein (inaptitude, ex-invalidité)
#                          [C : DREES, fiche 17 — part des départs pour inaptitude et ex-invalidité et part avec décote]
TAUX_REMPLACEMENT_CIBLE = 0.72
ASPA_2024 = 1_012.02 * 12
EVTS = {"a0": "entree", "v": "retraite", "enf": "mere"}


def _dreq(generation, regle):
    import m9_retraites as R9
    dspec = R9.decomposer(regle)[1] or "actuelle"
    out = np.empty(len(generation))
    for g in np.unique(generation):
        out[generation == g] = R9.duree_requise(int(g), dspec)
    return out


def _aod(generation, regle):
    import m33_trajectoires as M33
    return M33.aod(np.asarray(generation), regle)


def initialiser(P: pd.DataFrame, annee: int = 2024) -> dict:
    """Ajoute les colonnes de carrière (trim, sam, a0, enfants) ; renvoie le diagnostic d'imputation."""
    v = P.vivant
    gs = P.GS.astype(str).str[:1]
    u0 = uniforme(P.id, annee, "entree")
    a0 = gs.map(A0).fillna(20.0).to_numpy() + (u0 - 0.5) * 4
    u1 = uniforme(P.id, annee, "retraite")
    val = P.sexe.map(VALIDATION).to_numpy() * (1 - DISPERSION + 2 * DISPERSION * u1)
    val = np.where(P.etat.eq("I") & (P.age >= 25), val * 0.8, val)
    val = np.where(gs.eq("8") & ~P.etat.isin(["E", "U"]), val * 0.5, val)
    val = np.clip(val, 0.0, 1.0)
    trim = 4 * np.clip(P.age.to_numpy() - a0, 0, None) * val
    # MDA : mères
    u2 = uniforme(P.id, annee, "mere")
    cum = np.cumsum([p for _, p in ENFANTS])
    n_enf = np.searchsorted(cum, u2).clip(0, 3)
    # enfants présents dans le ménage pour les femmes jeunes
    enf_men = (P.age < 18).groupby(P.men).sum()
    jeunes = (P.sexe == "F") & (P.age < 35)
    n_enf = np.where(jeunes, np.minimum(P.men.map(enf_men).fillna(0).to_numpy(), 4), n_enf)
    femme = (P.sexe == "F").to_numpy() & (P.age >= 18).to_numpy()
    trim = trim + np.where(femme, MDA_PAR_ENFANT * n_enf, 0)
    P["a0"] = a0
    P["trim"] = np.where((P.age >= 16) & (P.etat != "R"), np.round(trim), 0.0)
    P["sam"] = np.where(P.etat != "R", KAPPA_SAM * P.sal_ref.astype(float), 0.0)
    P["n_enfants"] = np.where(femme, n_enf, 0)
    P["decote_trim"] = 0.0
    P["inapte"] = False
    P["surcote_trim"] = 0.0
    return {"trim_moyen_50_59_H": float(np.average(P.trim[v & P.age.between(50, 59) & (P.sexe == "H")],
                                                    weights=P.poids[v & P.age.between(50, 59) & (P.sexe == "H")])),
            "trim_moyen_50_59_F": float(np.average(P.trim[v & P.age.between(50, 59) & (P.sexe == "F")],
                                                    weights=P.poids[v & P.age.between(50, 59) & (P.sexe == "F")]))}


def calibrer_tau(P: pd.DataFrame, regle: str = "actuelle", annee: int = 2024) -> float:
    """τ tel que la pension moyenne des liquidants hypothétiques (personnes de 60 à 64 ans non retraitées, à leur
    durée de fin de carrière projetée à l'AOD) égale 72 % de leur dernier salaire."""
    m = P.vivant & P.age.between(60, 64) & (P.etat != "R") & (P.sal_ref > 0)
    x = P[m]
    aod = _aod(x.generation.to_numpy(), regle)
    D = x.trim.to_numpy() + 4 * np.clip(aod - x.age.to_numpy(), 0, None) * x.etat.isin(["E", "U"]).to_numpy()
    p1 = pension_formule(x.sam.to_numpy(), D, _dreq(x.generation.to_numpy(), regle), np.maximum(x.age.to_numpy(), aod),
                         aod, 1.0, plancher=0.0)
    w = x.poids.to_numpy()
    return float(TAUX_REMPLACEMENT_CIBLE * (w * x.sal_ref.to_numpy()).sum() / (w * p1[0]).sum())


def pension_formule(sam, D, dreq, age, aod, tau, plancher=None, defl=1.0):
    manque = np.clip(dreq - D, 0, None)
    manque = np.minimum(manque, np.clip(4 * (AAD - age), 0, None))
    manque = np.minimum(manque, MAX_DECOTE)
    sur = np.clip(np.minimum(D - dreq, 4 * (age - aod)), 0, None)
    p = tau * sam * np.minimum(1.0, D / np.maximum(dreq, 1)) * (1 - DECOTE_TRIM * manque + SURCOTE_TRIM * sur)
    if plancher is None:
        plancher = 0.7 * ASPA_2024 * defl
    # plancher (minimum contributif et minimum vieillesse, approchés) seulement pour une personne ayant validé des droits
    return np.where(np.asarray(D) > 0, np.maximum(p, plancher), p), manque, sur


def prolonger(P: pd.DataFrame, t: int, prix: float):
    """Trimestres et SAM de l'année t (statuts déjà tirés par M33)."""
    v = P.vivant & (P.etat != "R") & (P.age >= 16)
    e = v & (P.etat == "E")
    u = v & (P.etat == "U")
    # AVPF : mère inactive d'un enfant de moins de 3 ans dans le ménage
    petit = P.vivant & (P.age < 3)
    men_petit = set(P.men[petit])
    avpf = v & (P.etat == "I") & (P.sexe == "F") & P.men.isin(men_petit) & P.LIENF.astype(str).isin(["1", "2"])
    P.loc[e, "trim"] += 4
    P.loc[u, "trim"] += np.where(P.loc[u, "duree_chomage"] <= 1, 4, 2)
    P.loc[avpf, "trim"] += 4
    P.loc[v, "sam"] = P.loc[v, "sam"] * prix
    mieux = e & (P.salaires > P.sam)
    P.loc[mieux, "sam"] = P.loc[mieux, "sam"] + (P.loc[mieux, "salaires"] - P.loc[mieux, "sam"]) / 25.0
    nouveau = e & (P.sam <= 0)
    P.loc[nouveau, "sam"] = P.loc[nouveau, "salaires"] / 25.0


def naissances(P: pd.DataFrame, meres_id) -> None:
    m = P.id.isin(meres_id)
    P.loc[m, "trim"] += MDA_PAR_ENFANT
    P.loc[m, "n_enfants"] += 1


def droit_de_liquider(P: pd.DataFrame, idx, regle: str, t: int):
    """(peut liquider, aod, dreq) pour les personnes idx : AOD atteint, ou carrière longue à AOD − 2."""
    g = P.generation[idx].to_numpy()
    aod = _aod(g, regle)
    dreq = _dreq(g, regle)
    age = P.age[idx].to_numpy()
    cl = (P.a0[idx].to_numpy() < 20) & (P.trim[idx].to_numpy() >= dreq) & (age >= aod - 2)
    return (age >= aod) | cl, aod, dreq


def liquider(P: pd.DataFrame, idx, regle: str, t: int, tau: float, defl: float):
    """Pension des personnes idx qui liquident en t ; enregistre décote et surcote."""
    g = P.generation[idx].to_numpy()
    aod = _aod(g, regle)
    dreq = _dreq(g, regle)
    age = P.age[idx].to_numpy().astype(float)
    sam = np.where(P.sam[idx].to_numpy() > 0, P.sam[idx].to_numpy(), KAPPA_SAM * P.sal_ref[idx].to_numpy())
    p, manque, sur = pension_formule(sam, P.trim[idx].to_numpy(), dreq, age, np.minimum(aod, age), tau, defl=defl)
    if "inapte" in P.columns:
        ina = P.inapte[idx].fillna(False).to_numpy().astype(bool)
        if ina.any():
            p2, _, _ = pension_formule(sam, np.maximum(P.trim[idx].to_numpy(), 0), dreq, np.full(len(age), float(AAD)),
                                       np.minimum(aod, age), tau, defl=defl)
            p = np.where(ina, p2, p)
            manque = np.where(ina, 0.0, manque)
    P.loc[idx, "decote_trim"] = manque
    P.loc[idx, "surcote_trim"] = sur
    return p
