"""M31 — Marché du travail structurel (refonte v2, priorité 2 ; lacunes MAC-03, MAC-04).

Ce module rassemble les hypothèses du marché du travail qui étaient dispersées dans `simulateur/executer.py`
(diffusion du SMIC, groupes de salaires, élasticités) et documente la détermination du chômage structurel en
configuration v2 (`M8.SPEC["marche_travail"] = "ws"`).

1. Courbe de salaire (WS) et règle de prix (PS)
   L'équation de salaire estimée (M7, P4) s'écrit
       Δln w = … + γ (u − u_b) + λ [ln w − ln pva − ln prod − Σ]_{t−1}
   avec γ = −0,004 [C] et λ = −0,091 [E]. À l'équilibre, la règle de prix (M18 : prix de VA = marge × coût, frontière
   des prix de facteurs) fixe la part des salaires ; l'équation de salaire n'est alors stationnaire que si
       u = u_b + Σ / β,   β = γ / λ ≈ 0,044 par point de chômage
   (semi-élasticité de long terme du salaire au chômage ; Mésange 2017 : 0,018 [L], variante « ancrage fort » de M23 :
   β ≈ 0,022). Σ regroupe les déplacements de la cible de long terme du coût salarial :
     - coin socio-fiscal (cotisations employeurs, CSG sur les revenus d'activité) avec une élasticité SIGMA_W = 1 [L,
       Mésange 2017 : indexation unitaire imposée du salaire super-brut sur le coin] ;
     - SMIC : part permanente de la hausse (salariés rémunérés au SMIC, ancrés par la règle légale) [H : groupes v1.2].
   u* = u_b + Σ/β est le chômage structurel ENDOGÈNE : il n'est plus fixé à la main par la traduction des mesures.
   Il alimente la fermeture et l'emploi structurel (potentiel).

2. Fermeture (v2)
   La fermeture porte sur l'écart de chômage au chômage structurel endogène (`fermeture_mode = "chomage"`) : un
   supplément de demande Z, proportionnel à l'écart cumulé (ρ), représente les canaux de rééquilibrage non modélisés
   explicitement (compétitivité de moyen terme, politique monétaire de la zone euro, conditions financières). Elle ne
   fixe plus le résultat : la cible u* dépend des mesures. L'anticipation du potentiel (θ) est supprimée : elle portait
   la quasi-totalité de la baisse du PIB l'année suivant un choc d'actifs (0,41 point pour 1 % d'actifs, Mésange : 0,04).
   ρ est calibré sur les profils de Mésange 2017 (variantes population active et cotisations), voir
   `labo/fiches/MAC/calibrage_rho.md`. Le supplément Z est publié à chaque simulation.

3. Effet de composition du SMIC (substitution entre groupes de salaires, à coût moyen donné)
   Repris de la v1.2 (audit C-01) : la hausse du coût RELATIF des groupes bas réduit leur emploi (élasticité 0,3 /
   0,6 / 1,0) ; cet effet relève du chômage structurel de composition et s'ajoute à l'effet WS (Σ), qui porte sur le
   niveau moyen de la cible salariale. Pas de double compte : l'effet WS est calculé sur la seule part permanente
   (salariés au SMIC), l'effet de composition sur les écarts de diffusion entre groupes.
"""
from __future__ import annotations

import numpy as np

# SMIC segmenté [H, ordres de grandeur DARES et Insee] : (part de l'emploi salarié, part de la masse salariale)
SMIC_GROUPES = {
    "au SMIC (≤ 1,05)": (0.17, 0.08), "1,05 à 1,3 SMIC": (0.20, 0.14), "1,3 à 1,6 SMIC": (0.18, 0.15),
    "1,6 à 2 SMIC": (0.15, 0.15), "plus de 2 SMIC": (0.30, 0.48)}
# diffusion d'une hausse du SMIC au salaire du groupe [L : Goarant et Muller 2011 ; Aeberhardt et al. 2017]
SMIC_DIFFUSION = {"basse": (1.0, 0.25, 0.08, 0.0, 0.0), "centrale": (1.0, 0.5, 0.25, 0.1, 0.0),
                  "haute": (1.0, 0.7, 0.4, 0.2, 0.05)}
# élasticité de l'emploi d'un groupe à son coût salarial relatif [L : Kramarz et Philippon 2001 ; allègements]
ELAST_EMPLOI_COUT_RELATIF = {"basse": 0.3, "centrale": 0.6, "haute": 1.0}
PART_SALARIES = 0.88          # part des salariés dans l'emploi [D]
MONTEE_COMPOSITION = 3        # années de montée en charge de l'effet de composition [H]
# part du salaire brut dans le coût salarial (D1) : assiette de la CSG sur les revenus d'activité [C : comptes 2024]
PART_BRUT_D1 = 0.72


def smic(h: float, niveau: str = "centrale", elasticite: float | None = None) -> dict:
    """Décomposition d'une hausse relative h du SMIC (0,15 pour +15 %) :
    - masse : hausse de la masse salariale l'année de la mesure (diffusion, transitoire au-delà de la part permanente) ;
    - permanente : déplacement permanent de la cible salariale (salariés au SMIC) → Σ de la courbe WS ;
    - composition_pt : chômage structurel de composition (points), à atteindre en MONTEE_COMPOSITION ans."""
    dif = SMIC_DIFFUSION[niveau]
    grp = list(SMIC_GROUPES.values())
    dm = sum(g[1] * d * h for g, d in zip(grp, dif))
    perm = grp[0][1] * h
    eps = elasticite or ELAST_EMPLOI_COUT_RELATIF[niveau]
    demp = -eps * sum(g[0] * (d * h - dm) for g, d in zip(grp, dif))
    return {"masse": dm, "permanente": perm, "composition_pt": -demp * 100 * PART_SALARIES, "elasticite": eps,
            "diffusion": dict(zip(SMIC_GROUPES, dif))}


def coin_cotisations_employeurs(md_eur: float, d1_eur: float) -> float:
    """Variation (log) du coin socio-fiscal pour une variation md (€) des cotisations employeurs (D1 : rémunérations)."""
    return float(np.log1p(md_eur / d1_eur))


def coin_csg_activite(points: float) -> float:
    """Variation (log) du coin pour une hausse de `points` de CSG sur les revenus d'activité (assiette ≈ salaire brut)."""
    return float(np.log1p(points / 100 * PART_BRUT_D1))


# ------------------------------------------------------------------------------------------------------------------
# 4. Âge légal de la retraite (refonte v2, V2-04) — paramètres différenciés, configuration « ws » seulement.
#    Sources : labo/fiches/V2/sources_calibration.md (nature de chaque nombre). v1.2 (p4) n'utilise aucun d'eux.
# ------------------------------------------------------------------------------------------------------------------
RETRAITE = {
    # Relèvement : part des actifs seniors supplémentaires qui restent EN EMPLOI.
    #   Rabaté et Rochut (COR 2016, doc 11), double différence, échantillon CNAV, statut à 60 ans, générations 1952-53
    #   vs 1950-51 : emploi +15,2 pts (RG +13,5, hors RG +1,7) pour chômage +13,3 → 15,2 / 28,5 = 0,53 [E, causal, CT].
    #   Dubois et Koubi (Insee Analyses 30, 2017), enquête Emploi, 60 ans : emploi +17 / +16 pts pour activité +24 / +22
    #   → 0,71 / 0,73 [E, causal, CT]. Centre retenu 0,62 ; fourchette 0,53-0,73. La valeur v1.2 (0,89, Δ emploi /
    #   Δ activité des 60-64 ans 2010-2019) est descriptive et mêle la conjoncture : non retenue en v2.
    "k_relevement": 0.62,
    # Abaissement : part des actifs sortants qui étaient en emploi [D : taux d'emploi / taux d'activité des 60-64 ans,
    # enquête Emploi 2024 : 0,42/0,45 ≈ 0,93 pour les femmes, 0,42/0,46 ≈ 0,93 pour les hommes ; ramené à 0,75 [H] car
    # les sortants supplémentaires sont surreprésentés parmi les chômeurs et les seniors en fin de droits — sources
    # descriptives seulement, aucune estimation causale publiée sur un abaissement].
    "k_abaissement": 0.75,
    # Abaissement : part des emplois libérés pourvus par des chômeurs (remplacement). Aucune estimation causale ; la
    # littérature (substitution jeunes-seniors, Boeri et al. 2022 ; Insee) rejette un remplacement « un pour un » [H].
    # Variantes 0 ; 0,25 (central) ; 0,5. Le remplacement réduit le chômage, il ne crée pas d'emploi.
    "remplacement_abaissement": 0.25,
    # Coût des substitutions hors assurance chômage (invalidité, maladie, minima), en part de l'économie brute de
    # pensions [D, indicatif] : Rabaté et Rochut estiment le report total vers les autres prestations à ≈ 1/3 de
    # l'économie ; les transitions vers invalidité + maladie (+7,3 pts) représentent ≈ 35 % des transitions vers des
    # dispositifs indemnisés (chômage +13,3 pts) → ≈ 0,12. L'assurance chômage est déjà calculée par le modèle (ARE sur
    # les chômeurs) : non recomptée ici. Fourchette 0,08-0,17. Appliqué symétriquement (abaissement : économie).
    "substitution_hors_are": 0.12,
    # Productivité relative des seniors maintenus (valeur ajoutée comptée dans le PIB) [H : 1 = moyenne]. None : non comptée.
    "va_seniors": 1.0,
    # Transmission de l'âge légal à l'âge effectif : facteur sur Δ actifs, Δ emploi et Δ pensions de M9 (approximation
    # de premier ordre : les trois sont proportionnels au décalage effectif). 1 = M9 brut (profil d'activité estimé
    # 2003-2019 dont TOUTE la partie 55-74 ans se décale avec l'AOD, rampe de sorties précoces comprise : ≈ 0,7
    # génération d'actifs par année d'AOD, tendance des sorties précoces et réforme confondues).
    # Central 0,6 [calibré, deux recoupements indépendants] : (i) effets causaux à l'âge juste inférieur au nouvel AOD
    # (Rabaté-Rochut : activité +28,5 pts ; Dubois-Koubi : +22 à +24 pts), soit ≈ 0,3-0,45 génération par année d'AOD
    # en ajoutant les carrières longues ; (ii) COR 2026 doc 2 (Prisme, trois modèles) : emploi +210 à +230 milliers à
    # long terme pour +1 an, PIB +0,7 à +0,93 %, solde primaire +0,2 à +0,42 pt ; p5 avec 0,6 : +307 milliers, +1,0 %,
    # +0,38 pt (v204_calibration_retraite.csv). Variantes 1,0 (M9 brut) et 0,5.
    "transmission": 0.6,
}
RETRAITE_DEFAUT = dict(RETRAITE)


def emploi_retraite(d_actifs, k_haut=None, k_bas=None, r=None):
    """Emplois (même unité que d_actifs) associés à une variation d'actifs seniors due à l'âge légal. Asymétrique :
    relèvement (d > 0) : k_relevement · d (maintien dans l'emploi existant) ;
    abaissement (d < 0) : k_abaissement · (1 − r) · d (emplois libérés non pourvus)."""
    kh = RETRAITE["k_relevement"] if k_haut is None else k_haut
    kb = RETRAITE["k_abaissement"] if k_bas is None else k_bas
    rr = RETRAITE["remplacement_abaissement"] if r is None else r
    return d_actifs.where(d_actifs >= 0, 0.0) * kh + d_actifs.where(d_actifs < 0, 0.0) * kb * (1 - rr)
