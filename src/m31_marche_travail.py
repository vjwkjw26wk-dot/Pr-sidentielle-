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
