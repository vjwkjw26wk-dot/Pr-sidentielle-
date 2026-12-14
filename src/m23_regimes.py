"""M23 — Environnement, régimes de politique économique et programmes (phase 5, lot 5.0).

Toute simulation = Environnement × Régime × Programme :
  - Environnement : modèle (configuration SPEC), exogènes de la référence calibrées une seule fois (recalage 2023-2025,
    FMI 2026-2031, hypothèses de long terme, termes de calage) pour une convention de dépense donnée ; mis en cache.
  - Régime : règle budgétaire (aucune, stabilisation de la dette, ajustement progressif), politique monétaire (taux
    exogènes ; règle BCE au lot 5.2), jeu de paramètres fragiles. Appliqué SANS recalibrer l'environnement.
  - Programme : mesures (fonction qui modifie une copie des exogènes).

Effet d'un programme : Δ(P | E, R) = Y(E, R, P) − Y(E, R, ∅). Par défaut la règle budgétaire est FIGÉE : la trajectoire
d'effort calculée sur la référence (E, R, ∅) est imposée telle quelle à la simulation avec programme (le coût du
programme n'est pas compensé). Mode ACTIF : la règle réagit aussi au programme.

Règle budgétaire (note 22, § 1.3), en points de PIB, calculée au début de l'année t avec les seules années < t :
  s       = solde primaire − ε × écart de production (solde primaire ajusté du cycle)
  s̄_t     = (r̄ − ḡ) / (1 + ḡ) × d_{t−1}            r̄ : taux apparent, ḡ : croissance nominale du PIB potentiel,
                                                     moyennes des 3 dernières années
  s*_t    = s̄_t (stabilisation) ;  s̄_t + β (d_{t−1} − d*) (ajustement progressif)
  Δe_t    = clip(α (s*_t − s_{t−1}), plancher, plafond) ; 0 si écart de production < −écart_suspension
            plancher = 0 (asymétrique, central) ou −plafond (symétrique, variante)
  e_t     = e_{t−1} + Δe_t   (effort ex ante cumulé, réparti entre instruments selon `parts`)
"""
from __future__ import annotations

import contextlib
import copy
import hashlib
import json
import time
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

import m7_equations as E
import m8_modele as M8
import m8_reference as RF
import m9_retraites as R9

INSTRUMENTS = ("conso_publique", "prestations", "impots_menages", "impots_produits", "investissement_public")
# L2-F1 (13 déc. 2026) : « investissement_public » = coupe de la FBCF des APU (volume, points du PIB de base), part nulle
# dans toutes les règles existantes ; sert à tester les restrictions d'investissement imposées par une règle budgétaire
# règle d'or D : clés de répartition de l'effort [H] (rapport v4.0, chap. 7)
CLES_REGLE_D = {"central": {"conso_publique": 0.32, "prestations": 0.28, "impots_menages": 0.25, "impots_produits": 0.15},
                "cle_depenses": {"conso_publique": 0.53, "prestations": 0.47},
                "cle_prelevements": {"impots_menages": 0.60, "impots_produits": 0.40}}


# ------------------------------------------------------------------------------------------------------------- régimes
@dataclass
class RegleBudgetaire:
    type: str = "aucune"                   # "aucune" | "stabilisation" | "ajustement"
    debut: int = 2027
    alpha: float = 0.5
    beta: float = 0.02
    dette_cible: float = 90.0              # % du PIB (seuil de la clause de sauvegarde de la dette, règles UE 2024)
    plafond: float = 0.5                   # point de PIB par an
    symetrique: bool = False               # True : l'effort peut aussi diminuer (plancher = −plafond)
    ecart_suspension: float = 1.5          # clause d'écart : pas d'effort si écart de production < −1,5 point
    epsilon: float = 0.5                   # semi-élasticité du solde au cycle (ordre de grandeur UE)
    parts: dict = field(default_factory=lambda: {"conso_publique": 0.30, "prestations": 0.20,
                                                 "impots_menages": 0.30, "impots_produits": 0.20})
    mode: str = "figee"                    # "figee" | "active" (pour l'évaluation des programmes)
    # ---- règle d'or D (lot 1, réimplémentation de la v4.0 d'après la spécification du rapport v4.0, chap. 7) ----------
    d_plafond_effort: float = 0.8          # variation maximale de l'effort, point de PIB par an
    d_effort_max: float | None = None      # effort cumulé maximal (point de PIB) : borne de faisabilité politique [H]
    d_reaction: float = 0.8                # part de l'écart de l'année précédente comblée [H]
    d_amelioration: float = 0.5            # amélioration annuelle exigée du solde courant net ajusté (C2) [H, note doc.]
    d_frein: float = 0.25                  # relèvement de la cible C2 par le frein à la dette (C3), plafonné à 1 point
    d_frein_max: float = 1.0
    d_plafonds_ue: dict = field(default_factory=lambda: {2027: 1.2, 2028: 1.2, 2029: 1.1, 2030: 1.1, 2031: 1.1})
    d_marge_dette: float = 0.5             # après 2031 : croissance potentielle nominale − 0,5 pt si dette > 90 % [H]
    d_delta_kg: float = 0.06               # dépréciation du capital public [H] ; K initial tel que CCF/FBCF = 0,86 [F indirect]
    d_ccf_fbcf: float = 0.86
    d_fbcf_pib: float = 4.4                # FBCF des APU, % du PIB [F 2025] (+ investissement additionnel des programmes)
    d_recettes_ref: dict | None = None     # taux de prélèvement de la référence sans règle (C1 : mesures en recettes)
    d_clause_max: int = 2                  # lot 2 : durée maximale de la clause de récession (années consécutives) [H]
    d_clause_ancienne: bool = False        # True : clause v4.0 (toute baisse du PIB réel, sans report) — contrôle
    d_report: bool = False                 # audit E (E-A4) : report explicite de l'effort (double compte avec la règle intégrale)
    d_clause_repos: int = 3                # audit E (E-A1) : années hors clause avant un nouvel épisode [H]

    def __post_init__(self):
        assert self.type in ("aucune", "stabilisation", "ajustement", "regle_or_D"), self.type
        assert self.mode in ("figee", "active"), self.mode
        assert abs(sum(self.parts.values()) - 1) < 1e-9 and set(self.parts) <= set(INSTRUMENTS)


@dataclass
class ObjectifBudgetaire:
    """Lecture « par objectifs budgétaires » d'un programme (finalisation 2026-11) : trajectoire cible du solde public
    (% du PIB, solde effectif) annoncée par le candidat, atteinte par un effort supplémentaire réparti sur les
    instruments `parts`, en plus des mesures documentées et de la règle du régime. L'effort est calculé chaque année
    à partir du solde de l'année précédente (Δe = α (cible_t − s_{t−1}), borné par ±plafond) puis la cible est
    corrigée de l'écart réalisé sur plusieurs passes (`simuler_objectif`). Toutes les valeurs sont des hypothèses de
    lecture [H], la cible étant celle du candidat [D, source dans m27_corpus]."""
    cibles: dict = field(default_factory=dict)      # {année: solde cible en % du PIB} ; interpolation linéaire, tenue après
    parts: dict = field(default_factory=lambda: {"conso_publique": 0.5, "prestations": 0.5})
    debut: int = 2027
    alpha: float = 1.0
    plafond: float = 2.0
    nom: str = "objectif"

    def __post_init__(self):
        assert abs(sum(self.parts.values()) - 1) < 1e-9 and set(self.parts) <= set(INSTRUMENTS)

    def cible(self, t):
        if not self.cibles:
            return None
        ks = sorted(self.cibles)
        if t <= ks[0]:
            return float(self.cibles[ks[0]])
        if t >= ks[-1]:
            return float(self.cibles[ks[-1]])
        return float(np.interp(t, ks, [self.cibles[k] for k in ks]))


from m24_monetaire import RegimeMonetaire as ReglesMonetaire, AppliqueurMonetaire  # noqa: E402  (lot 5.2)


# Jeux de paramètres fragiles applicables sans réestimation ni recalibration (note 22, § 3.3). σ et le partage
# prix-marges demandent une autre configuration du modèle (réestimation) : ils relèvent de l'environnement.
JEUX_PARAMETRES = {
    "central": {},
    "ancrage_faible": {"phillips": 2.0, "kappa_prix": 2.0},
    "ancrage_fort": {"phillips": 0.5, "kappa_prix": 0.5},
    # lot 5.3 : retour au potentiel (paramètre le plus influent à moyen terme, rapport 21 § 5.5)
    "fermeture_lente": {"fermeture_rho": 0.1},
    "fermeture_rapide": {"fermeture_rho": 0.3},
    "fermeture_chomage": {"fermeture_mode": "chomage", "fermeture_rho": 0.15},
}


# Lot 5.3 : paramètres structurels modifiables sans recalibration (registre). Valeurs : central, bas, haut ; statut :
# [E] estimé, [C] calibré, [L] littérature, [H] hypothèse. « cible » : où la valeur est appliquée.
STRUCTURELS = {
    # comportements de M8 (surcharge par Exogenes.comportements)
    "PSI_TAUX": ("comportements", 0.2, 0.1, 0.4, "[L]", "consommation : −% par point de taux réel (FR-BDF, Mésange : 0,1-0,4)"),
    "PSI_CHOMAGE": ("comportements", 0.3, 0.1, 0.5, "[H/L]", "épargne de précaution : −% de consommation par point de chômage"),
    "SEMI_ELAST_IS": ("comportements", 0.8, 0.2, 1.5, "[L]", "transfert de bénéfices : semi-élasticité de la base de l'IS (Heckemeyer et Overesch 2017)"),
    "PART_IS_MULTINAT": ("comportements", 0.5, 0.3, 0.7, "[C]", "part de l'IS acquittée par les groupes multinationaux"),
    "THETA_TRESORERIE": ("comportements", 0.10, 0.0, 0.3, "[H]", "part des profits conservés réinvestie (contrainte de trésorerie)"),
    "THETA_ANTICIPATION": ("comportements", 0.75, 0.5, 1.0, "[E]", "anticipation du potentiel (phase 3.1, inférence indirecte)"),
    # compte des sociétés (M21, Exogenes.variante_societes)
    "mu_taux": ("societes", None, 0.35, 0.83, "[E]", "vitesse de renouvellement du taux apparent des SNF (0,60 estimé 1999-2024)"),
    "phi_dette": ("societes", None, 0.5, 1.5, "[E]", "dette des SNF / besoin de financement (1,06 ± 0,31)"),
    "div_lissage": ("societes", 1.0, 0.3, None, "[H]", "vitesse d'ajustement des dividendes au taux de distribution (Lintner non identifié)"),
    "fiscalite_dividendes": ("societes", False, None, True, "[E fragile]", "effets de la contribution de 3 % et du PFU sur la distribution"),
    # politique monétaire et conditions financières (M24, RegimeMonetaire.surcharges)
    "bund_transmission": ("monetaire", None, 0.2, 0.6, "[E]", "Δ Bund / Δ Euribor (0,39 ± 0,09)"),
    "menages_vitesse": ("monetaire", None, 0.25, 0.6, "[E]", "vitesse d'ajustement des taux des crédits à l'habitat (0,43 ± 0,07)"),
    "entreprises_vitesse": ("monetaire", None, 0.6, 1.0, "[E]", "vitesse d'ajustement du coût du crédit aux SNF (0,93 ± 0,02)"),
    "bce_inflation": ("monetaire", None, 0.2, 0.6, "[E]", "réponse de court terme de la BCE à l'inflation (0,39 ± 0,18)"),
    "bce_activite": ("monetaire", None, 0.1, 0.5, "[E]", "réponse de court terme de la BCE à l'activité (0,30 ± 0,09)"),
    "prime_dette": ("monetaire", None, 0.007, 0.03, "[E]/[L]", "prime souveraine par point de dette (1,3 pb ; France seule 0,7 pb ; littérature 3 pb)"),
    "prime_solde": ("monetaire", None, 0.0, -0.118, "[E fragile]", "prime par point de solde (−1,5 pb hors crise ; −11,8 pb avec la crise)"),
}


@dataclass
class Regime:
    budgetaire: RegleBudgetaire = field(default_factory=RegleBudgetaire)
    monetaire: ReglesMonetaire = field(default_factory=ReglesMonetaire)
    parametres: str = "central"
    nom: str = ""
    structurels: dict = field(default_factory=dict)          # lot 5.3 : {nom du registre STRUCTURELS: valeur}

    def __post_init__(self):
        assert self.parametres in JEUX_PARAMETRES, self.parametres
        assert set(self.structurels) <= set(STRUCTURELS), set(self.structurels) - set(STRUCTURELS)
        sur = {k: v for k, v in self.structurels.items() if STRUCTURELS[k][0] == "monetaire"}
        if sur:
            self.monetaire = copy.deepcopy(self.monetaire)
            self.monetaire.surcharges = {**(self.monetaire.surcharges or {}), **sur}

    def description(self) -> dict:
        return {"nom": self.nom, "budgetaire": dict(vars(self.budgetaire)), "monetaire": dict(vars(self.monetaire)), "parametres": self.parametres}


def regime(code: str, monetaire: dict | str | None = None, structurels: dict | None = None, **kw) -> Regime:
    """Régimes nommés : R0 (aucune règle), R1 (stabilisation), R2 (ajustement progressif, central), R2_actif, R2_sym.
    `monetaire` : "exogene" (défaut), "bce" (règle de la BCE, prime souveraine estimée en écart à la référence), ou dict
    d'arguments de RegimeMonetaire."""
    base = {"R0": dict(type="aucune"), "R1": dict(type="stabilisation"), "R2": dict(type="ajustement"),
            "R2_actif": dict(type="ajustement", mode="active"), "R2_sym": dict(type="ajustement", symetrique=True),
            "RD": dict(type="regle_or_D", parts=dict(CLES_REGLE_D["central"]))}[code]
    par = kw.pop("parametres", "central")
    if monetaire is None or monetaire == "exogene":
        mon = ReglesMonetaire()
    elif monetaire == "bce":
        mon = ReglesMonetaire(type="bce", prime="ecart_reference")
    else:
        mon = ReglesMonetaire(**monetaire)
    return Regime(budgetaire=RegleBudgetaire(**{**base, **kw}), monetaire=mon, parametres=par, structurels=dict(structurels or {}),
                  nom=code + ("" if mon.type == "exogene" and mon.prime == "aucune" else f"+{mon.type}"))


def regime_lot1(code: str = "R2", fisher: bool = False, **kw) -> Regime:
    """Lot 1 (déc. 2026) : régime central proposé — règle budgétaire `code`, règle de la BCE (réaction à l'inflation et
    à l'activité de la zone, France = 20 %), prime souveraine non linéaire estimée (M24 « seuil_estime »). `fisher=True` :
    variante de contrôle où l'OAT suit en plus l'écart d'inflation française 1 pour 1."""
    return regime(code, monetaire={"type": "bce", "prime": "seuil_estime", "fisher": fisher}, **kw)


# Lot 1 (10 déc. 2026, arbitrage de Jean : option 2) : scénarios de prime souveraine. Spécifications cohérentes (pente
# au-delà du seuil et terme de solde issus de la MÊME estimation, labo/fiches/L1/l108_prime_2sls_hors_crise.py) :
#  "centrale"   : 2SLS, panel complet (dette instrumentée par t−3) : 1,0 pb/pt au-delà de 90 %, solde −13,7 pb/pt [E] ;
#  "haute"      : borne haute de la pente 2SLS (1,0 + 1,7 = 2,7 pb/pt), même terme de solde [E, borne] ;
#  "centrale_solde_hc" : 1,0 pb/pt avec le terme de solde hors crise (−4,0) — spécification mixte, contrôle ;
#  "historique" : OLS hors crise (3,1 pb/pt, solde −4,0) = regime_lot1 par défaut (résultats lot 1 inchangés) ;
#  "aucune"     : sans prime endogène (règle de la BCE conservée) — isole l'effet propre du mécanisme.
# La 2SLS hors crise donne 3,5 pb/pt (solde −4,2) : la pente basse du panel complet a pour contrepartie un canal du solde
# trois fois plus fort ; les deux coefficients doivent rester appariés (pas de double compte ni d'omission).
SCENARIOS_PRIME = {"centrale": {"prime_dette": 0.0, "prime_dette_sup": 0.010, "prime_solde": -0.1366},
                   "haute": {"prime_dette": 0.0, "prime_dette_sup": 0.027, "prime_solde": -0.1366},
                   "centrale_solde_hc": {"prime_dette": 0.0, "prime_dette_sup": 0.010, "prime_solde": -0.0403},
                   "historique": {}}


def regime_central(code: str = "R2", prime: str = "centrale", **kw) -> Regime:
    """Régime central après l'arbitrage du 10 déc. 2026 : regime_lot1 avec le scénario de prime `prime`
    (SCENARIOS_PRIME ou "aucune")."""
    if prime == "aucune":
        return regime(code, monetaire={"type": "bce", "prime": "aucune"}, **kw)
    return regime(code, monetaire={"type": "bce", "prime": "seuil_estime", **SCENARIOS_PRIME[prime]}, **kw)


REGIME_PRINCIPAL = "R2"
# refonte v2 : vitesse de la fermeture des variantes sur l'écart de chômage au chômage structurel endogène (part de l'écart
# résorbée par an) [C] : calibrée sur les profils de Mésange 2017 (labo/fiches/MAC/calibrage_rho.md) — 0,10 reproduit le
# long terme de la variante population active (0,89 contre 0,88) et la variante cotisations à 10 ans (1,30 contre 1,29).
# La v0.8 estimait ρ = 0,2 pour la fermeture sur l'écart de PIB avec anticipation (θ) : concept différent.
RHO_V2 = 0.10
# Lot 2 (13 déc. 2026) : productivité relative des seniors maintenus ou sortis, par leur composition d'éducation (M36, RP
# 2022, 60-66 ans contre l'ensemble des actifs occupés, salaires relatifs EU KLEMS) : 0,96 [D] au lieu de 1 [H]
VA_SENIORS_CONF = {"pF1": 0.96, "pF1_hc": 0.96, "pF1_r10": 0.96, "pF1_r35": 0.96, "pF2": 0.96, "pF2_cong": 0.96, "pF3": 0.96, "pF4": 0.96, "pF5": 0.96, "pG1": 0.96, "pG1_r10": 0.96, "pG1_r35": 0.96, "pG2": 0.96, "pG2_r10": 0.96, "pG2_r35": 0.96, "pG2_zf": 0.96, "pG2_r10_zf": 0.96, "pG2_r35_zf": 0.96, "pG2_phi0": 0.96, "pG2_b": 0.96, "pG2_r35_b": 0.96, "pG2_kbas": 0.96, "pG2_khaut": 0.96, "pG2_com": 0.96, "pH1": 0.96, "pAC1": 0.96, "pH2": 0.96, "pH1_b": 0.96, "pH2_b": 0.96, "pG2_comh2": 0.96, "pG2_comb2": 0.96, "pG2_p10": 0.96, "pG2_comh": 0.96, "pG2_comb": 0.96, "pF3_r10": 0.96, "pF3_r35": 0.96, "pF3_zf": 0.96, "pF3_r35_zf": 0.96, "pF3_r10_zf": 0.96, "pF3_phi0": 0.96, "pF3_r35_phi0": 0.96}
# D5 (11 déc. 2026) : vitesse de rappel de Z par configuration (demi-vie d'un écart de chômage après un choc de demande
# permanent : ρ 0,10 → ≈ 9 ans ; 0,20 → ≈ 5 ans ; 0,35 → ≈ 2-3 ans ; données 1975-2025 : 2 à 5 ans, labo/fiches/D5)
RHO_CONF = {"pZr05": 0.05, "pE3": 0.20, "pE4": 0.20, "pE5": 0.20, "pE5_sansZ": 0.20, "pE5_r10": 0.10, "pE5_r35": 0.35, "pE6": 0.20, "pE6_sansZ": 0.20, "pE6_r10": 0.10, "pE6_r35": 0.35, "pE7": 0.20, "pE7_sansZ": 0.20, "pE7_r10": 0.10, "pE7_r35": 0.35, "pE8": 0.20, "pE8_sansZ": 0.20, "pE8_r10": 0.10, "pE8_r35": 0.35, "pE8_zk": 0.20, "pE8_zf": 0.20, "pF1": 0.20, "pF1_hc": 0.20, "pF1_r10": 0.10, "pF1_r35": 0.35, "pF2": 0.20, "pF2_cong": 0.20, "pF4": 0.20, "pF5": 0.20, "pG1": 0.20, "pG1_r10": 0.10, "pG1_r35": 0.35, "pG2": 0.20, "pG2_r10": 0.10, "pG2_r35": 0.35, "pG2_zf": 0.2, "pG2_r10_zf": 0.1, "pG2_r35_zf": 0.35, "pG2_phi0": 0.2, "pG2_b": 0.2, "pG2_r35_b": 0.35, "pG2_kbas": 0.2, "pG2_khaut": 0.2, "pG2_com": 0.2, "pH1": 0.20, "pAC1": 0.20, "pH2": 0.20, "pH1_b": 0.20, "pH2_b": 0.20, "pG2_comh2": 0.2, "pG2_comb2": 0.2, "pG2_p10": 0.2, "pG2_comh": 0.2, "pG2_comb": 0.2, "pF3": 0.20, "pF3_r10": 0.10, "pF3_r35": 0.35, "pF3_zf": 0.20, "pF3_r35_zf": 0.35, "pF3_r10_zf": 0.10, "pF3_phi0": 0.20, "pF3_r35_phi0": 0.35, "pE3_sansZ": 0.20, "pE3_r10": 0.10, "pE3_r35": 0.35}
# refonte v2 (V2-02) : maintien dans l'emploi des seniors après un relèvement de l'âge (part k de M9, estimée) [E] ;
# False = variante « absorption par le marché du travail » (comportement de la v1.2 et de la première version de p5)
RETENTION_SENIORS_V2 = True
# refonte v2 : progressivité de l'IR en écart à la référence dans les configurations p5 (False : élasticité unitaire, v1.2)
PROGRESSIVITE_V2 = True
# refonte v2 (V2-01) : fermeture explicite p5x. Commerce (labo/fiches/V2/v201_commerce_estimation.py) :
#  - exportations : élasticité-prix ESTIMÉE (M7, forme en différences, 1997-2019 : −0,59, t = −2,4 ; stable entre
#    sous-périodes −0,46 / −0,69 ; effet de niveau permanent) — proche de Mésange 2017 (0,73 à long terme, agrégé) :
#    conservée telle quelle (None = paramètre estimé). L'ancienne valeur −1,0 n'avait pas de justification économétrique.
#  - importations : élasticité-prix de long terme non identifiée sur données annuelles (0,16 avec tendance de
#    pénétration, 0,8 sans tendance sur 2009-2019, λ instable) : CALIBRÉE sur Mésange 2017 (élasticité des importations
#    marchandes au prix d'importation, long terme : −0,35) [L, estimation externe trimestrielle 1984-2014].
#    L'ancienne valeur 0,6 est abandonnée ; variantes 0,16 (M7) et 0,8 (borne haute, 2009-2019 sans tendance).
#  - capacités de production (TUC) : hypothèse exploratoire de court terme, hors configuration centrale (p5x_cap).
P5X_ELAST_X, P5X_ELAST_M, P5X_MU_IMPORT = None, 0.35, 1.0
# refonte v2 : effet d'un point d'écart de chômage sur la croissance du salaire, recalibré pour que la semi-élasticité de
# long terme implicite β = γ/λ (λ ré-estimé avec γ) égale celle de Mésange 2017 (0,018) [C/L] ; v1.2 : −0,004 (β = 0,044)
PHILLIPS_V2 = -0.0019
PHILLIPS_W4 = -0.0025    # lot 2 : même cible β = 0,018 avec l'équation W4 (cible en prix à la consommation, λ ≈ −0,137) [C]


# ------------------------------------------------------------------------------------------------------- programmes
@dataclass
class Programme:
    nom: str = "aucun"
    appliquer: object = None               # fonction (modele, exogenes) -> None, modifie la copie des exogènes
    description: str = ""


PROGRAMME_NUL = Programme()


# ---------------------------------------------------------------------------------------------------- environnement
CONFIGURATIONS = {"p4": M8.configurer_phase4, "v09": M8.configurer_v09, "v08": M8.configurer_v08,
                  # lot 5.3 : environnements de sensibilité structurelle (calibrés une fois chacun)
                  "p4_sigma03": lambda: M8.configurer_phase4(sigma=0.3), "p4_sigma06": lambda: M8.configurer_phase4(sigma=0.6),
                  "p4_prix_v09": lambda: M8.configurer_phase4(prix_va="v09", tension_prix="v09"),
                  # refonte v2 : marché du travail endogène ; β = γ/λ = 0,018 (Mésange 2017) au central, 0,044 (v1.2) en variante
                  "p5": lambda: (M8.configurer_phase4(marche_travail="ws"), setattr(E, "PHILLIPS", PHILLIPS_V2)),
                  "p5_beta044": lambda: M8.configurer_phase4(marche_travail="ws"),
                  "p5abs": lambda: (M8.configurer_phase4(marche_travail="ws"), setattr(E, "PHILLIPS", PHILLIPS_V2)),
                  "p5x": lambda: (M8.configurer_phase4(marche_travail="ws"), setattr(E, "PHILLIPS", PHILLIPS_V2)),
                  "p5x_cap": lambda: (M8.configurer_phase4(marche_travail="ws"), setattr(E, "PHILLIPS", PHILLIPS_V2)),
                  # lot 1 (déc. 2026) : p5 + trajectoire de référence des taux « lot1 » (m8_reference.TRAJECTOIRE_OAT) ;
                  # à simuler avec REGIME_LOT1 (BCE, prime souveraine non linéaire estimée)
                  "p6": lambda: (M8.configurer_phase4(marche_travail="ws"), setattr(E, "PHILLIPS", PHILLIPS_V2),
                                 setattr(RF, "TRAJECTOIRE_OAT", "lot1")),
                  # p7 = p6 + dépenses d'éducation et de santé liées à la structure par âge dans la référence
                  "p7": lambda: (M8.configurer_phase4(marche_travail="ws"), setattr(E, "PHILLIPS", PHILLIPS_V2),
                                 setattr(RF, "TRAJECTOIRE_OAT", "lot1"), setattr(RF, "VIEILLISSEMENT_REFERENCE", True)),
                  # p8 (lot 2, L2-00) = p7 + cible salariale de long terme en salaire réel de consommation (M19 W4, convention
                  # de Mésange) au lieu de la part des salaires en prix de VA : supprime l'indétermination nominale de la
                  # boucle prix-salaires (la cible v0.9 w = pva·prod et la règle de prix pva = w/prod·marge sont
                  # colinéaires ; le niveau nominal ne dépendait que de l'indexation et de la courbe de Phillips) ; γ
                  # recalibré pour que β = γ/λ = 0,018 (Mésange) avec λ (W4) ≈ −0,137
                  "p8": lambda: (M8.configurer_phase4(marche_travail="ws", salaires="cible_conso"), setattr(E, "PHILLIPS", PHILLIPS_W4),
                                 setattr(RF, "TRAJECTOIRE_OAT", "lot1"), setattr(RF, "VIEILLISSEMENT_REFERENCE", True)),
                  # p9 (lot 2, chantier A, L2-02) = p8 + absorption des chocs d'offre (M8.OPTIONS_A) : choc de productivité
                  # traité comme un choc d'efficience du travail (cohérent avec la demande de travail CES et le potentiel),
                  # cible de capital sur la production anticipée et consommation sur le revenu permanent (écart d'offre non
                  # réalisé, nul face à un choc de demande). Même référence calibrée que p8 (options hors clé du cache).
                  "p9": lambda: (M8.configurer_phase4(marche_travail="ws", salaires="cible_conso", **M8.OPTIONS_A),
                                 setattr(E, "PHILLIPS", PHILLIPS_W4), setattr(RF, "TRAJECTOIRE_OAT", "lot1"),
                                 setattr(RF, "VIEILLISSEMENT_REFERENCE", True)),
                  # p10 (lot 1, 10 déc. 2026, chantier B) = p9 + corrections des finances publiques : OAT observées 2023-2025
                  # dans la trajectoire lot1, λ de M17 estimé sur la charge d'intérêts publiée 2023-2025, Euribor observé,
                  # régimes en points (M9 : pension à la liquidation des régimes complémentaires indexée sur les prix).
                  # Charge d'intérêts 2025 : 2,80 → 2,09 % du PIB (publié 2,20) ; 2026 : 2,59 (PLF 2027 : 2,6).
                  "p10": lambda: (M8.configurer_phase4(marche_travail="ws", salaires="cible_conso", dette_lambda="observe",
                                                       **M8.OPTIONS_A),
                                  setattr(E, "PHILLIPS", PHILLIPS_W4), setattr(RF, "TRAJECTOIRE_OAT", "lot1"),
                                  setattr(RF, "VIEILLISSEMENT_REFERENCE", True), setattr(RF, "OAT_LOT1_HISTORIQUE", True),
                                  setattr(RF, "TAUX_COURT_OBSERVE", True),
                                  setattr(R9, "PART_REGIMES_POINTS", R9.PART_REGIMES_POINTS_DEFAUT)),
                  # p11 (lot 2, 10 déc. 2026, audit global) = p10 + fermeture comptable : la demande ajoutée ou retirée par
                  # la fermeture des variantes (Zdev) est attribuée aux ménages (consommation, épargne) et aux branches
                  # (FBCF, capital, compte des sociétés). Même référence calibrée que p10.
                  "p11": lambda: (CONFIGURATIONS["p10"](), M8.SPEC.update({"fermeture_comptable": "secteurs"})),
                  # p12 = p10 + fermeture par l'extérieur : Zdev = variation des exportations nettes (contrepartie : solde
                  # extérieur), lecture « union monétaire » de la fermeture (diagnostic L2-03)
                  "p12": lambda: (CONFIGURATIONS["p10"](), M8.SPEC.update({"fermeture_comptable": "exterieur"})),
                  # p13 (lot 1, 10 déc. 2026, chantier P, L1-09) = p10 + pensions M9 corrigées : prix observés, liquidation
                  # suivant l'AOD et la durée requise, lissage infra-annuel des générations, régimes en points depuis 1996,
                  # montée en charge des 25 meilleures années, revalorisations Agirc-Arrco 2025-2026 observées
                  "p13": lambda: (CONFIGURATIONS["p10"](), setattr(R9, "PRIX_OBSERVES_REFERENCE", True),
                                  setattr(R9, "LIQUIDATION_AOD_INTEGRALE", True), setattr(R9, "LISSAGE_GENERATION", True),
                                  setattr(R9, "ANNEE_DEBUT_POINTS", 1996), setattr(R9, "PHASE_25_ANS", True),
                                  setattr(R9, "REGLES_AGIRC_ARRCO_COR", "observe")),
                  # chantier Z1 (10 déc. 2026, L2-03) : configurations EXPÉRIMENTALES de diagnostic de la fermeture des
                  # variantes, même référence calibrée que p13 (options hors clé du cache). pZ0 : Zdev = 0 (Z gelé à la
                  # référence) ; pZb05 / pZb1 : |Zdev| ≤ 0,5 / 1 % du PIB ; pZr05 : ρ divisé par 2 (voir charger) [H]
                  "pZ0": lambda: (CONFIGURATIONS["p13"](), M8.SPEC.update({"fermeture_variantes": "aucune"})),
                  "pZb05": lambda: (CONFIGURATIONS["p13"](), M8.SPEC.update({"fermeture_variantes": "bornee", "fermeture_borne": 0.5})),
                  "pZb1": lambda: (CONFIGURATIONS["p13"](), M8.SPEC.update({"fermeture_variantes": "bornee", "fermeture_borne": 1.0})),
                  "pZr05": lambda: CONFIGURATIONS["p13"](),
                  # ---- consolidation C (11 déc. 2026), configurations EXPÉRIMENTALES versionnées (labo/fiches/C) ----
                  # pC1 = p13 + corrections comptables : intérêts publics versés aux détenteurs, borne de φ relevée
                  "pC1": lambda: (CONFIGURATIONS["p13"](), M8.SPEC.update({"interets_detenteurs": True, "phi_borne_haute": 6.0})),
                  # pC2 = pC1 + marché du travail (population active → emploi → salaires → production) : m41_travail
                  "pC2": lambda: (CONFIGURATIONS["pC1"](), _mecanismes("travail_v1")),
                  # pC3 = pC1 + commerce extérieur et compétitivité : m40_commerce
                  "pC3": lambda: (CONFIGURATIONS["pC1"](), _mecanismes("commerce_v1")),
                  # pC4 = pC1 + effets de richesse et transmission des taux : m42_finance
                  "pC4": lambda: (CONFIGURATIONS["pC1"](), _mecanismes("finance_v1")),
                  # pC5 = pC1 + les trois mécanismes (candidate consolidée ; réduction de Z réglée dans charger)
                  "pC5": lambda: (CONFIGURATIONS["pC1"](), _mecanismes("travail_v1", "commerce_v1", "finance_v1"),
                                  setattr(RF, "CALAGE_EXPORT_PROJECTION", False)),
                  # pC5x = pC5 avec l'ancien calage de la référence (écart de croissance comblé par la FBCF ET les
                  # exportations) : option à arbitrer (voir labo/fiches/C/SYNTHESE_C5.md)
                  "pC5x": lambda: (CONFIGURATIONS["pC1"](), _mecanismes("travail_v1", "commerce_v1", "finance_v1")),
                  # ---- consolidation D (11 déc. 2026), EXPÉRIMENTALES (labo/fiches/D2) : pC5 et ses variantes
                  # D1 : règle de rigidité salariale (travail_regle) — p13 (cœur), ecart, aucune ; pC5 = nominale
                  "pD1_p13": lambda: (CONFIGURATIONS["pC5"](), M8.SPEC.update({"travail_regle": "p13"})),
                  "pD1_ecart": lambda: (CONFIGURATIONS["pC5"](), M8.SPEC.update({"travail_regle": "ecart"})),
                  "pD1_aucune": lambda: (CONFIGURATIONS["pC5"](), M8.SPEC.update({"travail_regle": "aucune"})),
                  # D2 : fermeture limitée à l'emploi marchand (même référence que pC5 : option sans effet sur la référence)
                  "pD2": lambda: (CONFIGURATIONS["pC5"](), M8.SPEC.update({"fermeture_perimetre": "marchand"})),
                  # pD3_* (arbitrage de Jean, 11 déc. : option C) : une part φ de la variation de l'emploi public (et des
                  # emplois directement financés) modifie durablement le chômage d'équilibre ; φ non identifié à ce stade
                  # → scénarios 0 (= pC5), 0,25, 0,5, 1 (= pD2) [H, voir labo/fiches/D2/SYNTHESE_D.md]
                  "pD3_25": lambda: (CONFIGURATIONS["pC5"](), M8.SPEC.update({"fermeture_part_publique": 0.25})),
                  "pD3_50": lambda: (CONFIGURATIONS["pC5"](), M8.SPEC.update({"fermeture_part_publique": 0.5})),
                  # D4 (11 déc. 2026) : φ central provisoire 0,25 (arbitrage de Jean) décomposé : participation p = 0,65
                  # (panel OCDE, labo/fiches/D4), éviction implicite c = 1 − φ − p = 0,10
                  "pE1": lambda: (CONFIGURATIONS["pC5"](), M8.SPEC.update({"fermeture_part_publique": 0.25, "emploi_public_strict": True,
                                                                           "participation_publique": 0.65})),
                  "pE1_p0": lambda: (CONFIGURATIONS["pC5"](), M8.SPEC.update({"fermeture_part_publique": 0.25, "emploi_public_strict": True})),
                  "pE1_phi0": lambda: (CONFIGURATIONS["pC5"](), M8.SPEC.update({"participation_publique": 0.65, "emploi_public_strict": True})),
                  "pE1_phi50": lambda: (CONFIGURATIONS["pC5"](), M8.SPEC.update({"fermeture_part_publique": 0.5, "emploi_public_strict": True,
                                                                                 "participation_publique": 0.65})),
                  # D6 (11 déc. 2026) : demande mondiale et compétitivité hors prix cohérentes en projection.
                  # pE2 : demande adressée (importations de l'UE) projetée avec son élasticité historique au PIB de la zone
                  # euro (2,46 sur 2012-2024 au lieu de 1,5), parts de marché à l'export dans la même métrique (−1,44 %/an
                  # amortie, inchangée), pénétration des importations à sa tendance 2012-2024 (+0,73 %/an au lieu de 1,35).
                  "pE2": lambda: (CONFIGURATIONS["pE1"](), setattr(RF, "ELAST_COMMERCE", 2.46),
                                  _m40(m_tendance_projection=0.73)),
                  # pE2_dm : variante « demande adressée FMI » : élasticité 1,5 conservée, parts de marché à leur tendance
                  # 2012-2024 mesurée sur la demande mondiale adressée à la France (−0,61 %/an), pénétration 0,73
                  "pE2_dm": lambda: (CONFIGURATIONS["pE1"](), _m40(x_tendance_projection=-0.61, m_tendance_projection=0.73)),
                  # pE2_m135 : pE2 avec la pénétration estimée sur 1983-2019 (sensibilité)
                  "pE2_m135": lambda: (CONFIGURATIONS["pE1"](), setattr(RF, "ELAST_COMMERCE", 2.46)),
                  "pE1_sansZ": lambda: (CONFIGURATIONS["pE1"](), M8.SPEC.update({"fermeture_variantes": "aucune"})),
                  # pE3 : candidate consolidée = pE2 (φ 0,25, p 0,65, commerce cohérent) + ρ = 0,20 (D5)
                  "pE3": lambda: CONFIGURATIONS["pE2"](),
                  "pE3_r10": lambda: CONFIGURATIONS["pE2"](),
                  "pE3_r35": lambda: CONFIGURATIONS["pE2"](),
                  # pE4 : pE3 + attribution comptable de l'écart de Z aux secteurs (60 % consommation des ménages, 40 %
                  # investissement des sociétés, option lot 2 « secteurs ») : cohérence stocks-flux des variantes
                  "pE4": lambda: (CONFIGURATIONS["pE2"](), M8.SPEC.update({"fermeture_comptable": "secteurs"})),
                  # pE5 (13 déc. 2026, D7) : pE3 + attribution de TOUTE la fermeture aux secteurs (référence comprise) +
                  # comptes extérieurs complétés (revenus secondaires, niveau des revenus primaires observé)
                  "pE5": lambda: (CONFIGURATIONS["pE2"](), M8.SPEC.update({"fermeture_comptable": "secteurs_total",
                                                                           "comptes_exterieurs": "v2"})),
                  # pE6 : comme pE5, mais toute la fermeture est attribuée à la consommation des ménages (pas de FBCF, donc
                  # pas de capital productif créé par Z : attribution purement comptable, la trajectoire réelle de pE3 est
                  # conservée). Dans pE5, la part FBCF augmente le capital, donc le potentiel, donc Z (boucle).
                  "pE6": lambda: (CONFIGURATIONS["pE5"](), M8.SPEC.update({"fermeture_part_investissement": 0.0})),
                  # pE7 (13 déc. 2026, D8) : pE6 + contreparties sectorielles des mesures (investissement hors APU porté par
                  # les sociétés emprunteuses ; prélèvements sur le patrimoine payés par l'épargne des ménages)
                  "pE7": lambda: (CONFIGURATIONS["pE6"](), M8.SPEC.update({"routage_flux": True})),
                  # pE8 (D8) : pE7 + revenus primaires tirés des stocks et PEN suivie dans le moteur (comptes_exterieurs v3)
                  "pE8": lambda: (CONFIGURATIONS["pE7"](), M8.SPEC.update({"comptes_exterieurs": "v3"})),
                  "pE8_r10": lambda: CONFIGURATIONS["pE8"](),
                  "pE8_r35": lambda: CONFIGURATIONS["pE8"](),
                  "pE8_sansZ": lambda: (CONFIGURATIONS["pE8"](), M8.SPEC.update({"fermeture_variantes": "aucune"})),
                  # allocations alternatives de Z (D8) : 60 % consommation / 40 % FBCF des sociétés, avec ou sans capital
                  "pE8_zk": lambda: (CONFIGURATIONS["pE8"](), M8.SPEC.update({"fermeture_part_investissement": 0.4})),
                  "pE8_zf": lambda: (CONFIGURATIONS["pE8"](), M8.SPEC.update({"fermeture_part_investissement": 0.4,
                                                                               "fermeture_capital": False})),
                  # Lot 2 (13 déc. 2026) : capital humain branché — pF1 = pE8 + productivité relative des seniors par leur
                  # éducation (M36) ; pF1_hc = pF1 + référence corrigée du ralentissement de l'effet de composition
                  "pF1": lambda: CONFIGURATIONS["pE8"](),
                  # L2-F1 (13 déc. 2026) : capital public, R&D et capital humain endogènes (M44), forfaits retirés
                  "pF2": lambda: (CONFIGURATIONS["pE8"](), _mecanismes_plus("capital_v1")),
                  "pF2_cong": lambda: (CONFIGURATIONS["pF2"](), _m44(congestion=1.0)),
                  # pF3 : pF2 + point d'indice limité au traitement indiciaire (L2-D8d) + dividendes bouclés par S12 (L2-D8c)
                  "pF3": lambda: (CONFIGURATIONS["pF2"](), M8.SPEC.update({"point_indice_corrige": True, "dividendes_s12": True})),
                  # pF4 : pF3 + routage v2 des flux des mesures (audit A3 : contribution à l'UE, exonération des heures
                  # supplémentaires, impôts de production)
                  "pF4": lambda: (CONFIGURATIONS["pF3"](), M8.SPEC.update({"routage_flux_v2": True})),
                  # pF5 : pF4 + inadéquations de métiers → chômage structurel (lot 3, M45 ; deux passes)
                  "pF5": lambda: (CONFIGURATIONS["pF4"](), _mecanismes_plus("metiers_v1")),
                  # L2-G2 (13 déc. 2026) : postes publics annoncés traduits en effectifs (Philippe H03, Mélenchon L26/L29)
                  "pG1": lambda: (CONFIGURATIONS["pF5"](), M8.SPEC.update({"postes_publics": True})),
                  "pG1_r10": lambda: CONFIGURATIONS["pG1"](), "pG1_r35": lambda: CONFIGURATIONS["pG1"](),
                  # L6-01 (13 déc. 2026) : paie publique indexée sur le salaire brut (cotisations des employeurs privés exclues)
                  "pG2": lambda: (CONFIGURATIONS["pG1"](), M8.SPEC.update({"paie_publique_brut": True, "conso_effectif_reference": True})),
                  "pG2_r10": lambda: CONFIGURATIONS["pG2"](), "pG2_r35": lambda: CONFIGURATIONS["pG2"](),
                  # émulateur v3 (13 déc. 2026, soir) : dimensions d'incertitude sur pG2
                  "pG2_zf": lambda: (CONFIGURATIONS["pG2"](), M8.SPEC.update({"fermeture_part_investissement": 0.4, "fermeture_capital": False})),
                  "pG2_r10_zf": lambda: CONFIGURATIONS["pG2_zf"](),
                  "pG2_r35_zf": lambda: CONFIGURATIONS["pG2_zf"](),
                  "pG2_phi0": lambda: (CONFIGURATIONS["pG2"](), M8.SPEC.update({"fermeture_part_publique": 0.0})),
                  "pG2_b": lambda: (CONFIGURATIONS["pG2"](), M8.SPEC.update({"coin_facteur": 0.41})),
                  "pG2_r35_b": lambda: CONFIGURATIONS["pG2_b"](),
                  "pG2_kbas": lambda: (CONFIGURATIONS["pG2"](), _m44(elast_g=0.04, elast_r=0.02, elast_e=0.15)),
                  "pG2_khaut": lambda: (CONFIGURATIONS["pG2"](), _m44(elast_g=0.12, elast_r=0.06, elast_e=0.45)),
                  "pG2_com": lambda: (CONFIGURATIONS["pG2"](), setattr(RF, "ELAST_COMMERCE", 1.5)),
                  # L5-03 : compétitivité-prix (m40, fourchettes documentées dans PARAMS_DOC) : élasticités basses / hautes
                  # référence alternative (13 déc. 2026) : productivité de long terme 1,0 % (scénario du COR) au lieu de 0,7 %
                  # AUD-11 (13 déc. 2026, expérimental) : vecteur de demande de Z cohérent avec les comptes (100 % consommation)
                  "pH1": lambda: (CONFIGURATIONS["pG2"](), M8.SPEC.update({"fermeture_vecteur_coherent": True})),
                  # Architecture de référence de travail C1 = configuration "pAC1" (le nom pC1 est historique, p13) (arbitrage Z3b, 14 déc. 2026) : pG2 + « autres dépenses » des
                  # variantes = volumes de LEUR référence revalorisés par les prix du PIB (ancrage automatique sur ref_traj,
                  # cf. _simuler) ; mesures discrétionnaires conservées en volume ; rémunérations publiques : règle pG2.
                  # Le central historique (pG2) est inchangé ; la référence de pC1 est identique à celle de pG2.
                  "pAC1": lambda: (CONFIGURATIONS["pG2"](), M8.SPEC.update({"regle_autres_depenses": "prix_pib"})),
                  "pH2": lambda: (CONFIGURATIONS["pH1"](), M8.SPEC.update({"fermeture_sans_fiscalite": True})),
                  "pH1_b": lambda: (CONFIGURATIONS["pH1"](), M8.SPEC.update({"coin_facteur": 0.41})),
                  "pH2_b": lambda: (CONFIGURATIONS["pH2"](), M8.SPEC.update({"coin_facteur": 0.41})),
                  "pG2_p10": lambda: (CONFIGURATIONS["pG2"](), setattr(RF, "PRODUCTIVITE_LT", 1.0)),
                  # audit commerce : variantes cohérentes (ré-ancrage 2025 ; importations FR-BDF hors énergie × 0,85)
                  "pG2_comb2": lambda: (CONFIGURATIONS["pG2"](), _m40(x_eta=-0.56, m_eta=-0.16, ancrage_elasticites=True)),
                  "pG2_comh2": lambda: (CONFIGURATIONS["pG2"](), _m40(x_eta=-1.27, m_eta=-0.94, ancrage_elasticites=True)),
                  "pG2_comb": lambda: (CONFIGURATIONS["pG2"](), _m40(x_eta=-0.56, m_eta=-0.16)),
                  "pG2_comh": lambda: (CONFIGURATIONS["pG2"](), _m40(x_eta=-1.27, m_eta=-1.11)),
                  # lot 5 : sensibilités et combinaisons (test d'additivité)
                  "pF3_r10": lambda: CONFIGURATIONS["pF3"](),
                  "pF3_r35": lambda: CONFIGURATIONS["pF3"](),
                  "pF3_zf": lambda: (CONFIGURATIONS["pF3"](), M8.SPEC.update({"fermeture_part_investissement": 0.4,
                                                                               "fermeture_capital": False})),
                  "pF3_r35_zf": lambda: CONFIGURATIONS["pF3_zf"](),
                  "pF3_r10_zf": lambda: CONFIGURATIONS["pF3_zf"](),
                  "pF3_phi0": lambda: (CONFIGURATIONS["pF3"](), M8.SPEC.update({"fermeture_part_publique": 0.0})),
                  "pF3_r35_phi0": lambda: CONFIGURATIONS["pF3_phi0"](),
                  "pF1_r10": lambda: CONFIGURATIONS["pE8"](),
                  "pF1_r35": lambda: CONFIGURATIONS["pE8"](),
                  "pF1_hc": lambda: CONFIGURATIONS["pE8"](),
                  "pE7_r10": lambda: CONFIGURATIONS["pE7"](),
                  "pE7_r35": lambda: CONFIGURATIONS["pE7"](),
                  "pE7_sansZ": lambda: (CONFIGURATIONS["pE7"](), M8.SPEC.update({"fermeture_variantes": "aucune"})),
                  "pE6_r10": lambda: CONFIGURATIONS["pE6"](),
                  "pE6_r35": lambda: CONFIGURATIONS["pE6"](),
                  "pE6_sansZ": lambda: (CONFIGURATIONS["pE6"](), M8.SPEC.update({"fermeture_variantes": "aucune"})),
                  "pE5_r10": lambda: CONFIGURATIONS["pE5"](),
                  "pE5_r35": lambda: CONFIGURATIONS["pE5"](),
                  "pE5_sansZ": lambda: (CONFIGURATIONS["pE5"](), M8.SPEC.update({"fermeture_variantes": "aucune"})),
                  "pE3_sansZ": lambda: (CONFIGURATIONS["pE2"](), M8.SPEC.update({"fermeture_variantes": "aucune"})),
                  "pE2_sansZ": lambda: (CONFIGURATIONS["pE2"](), M8.SPEC.update({"fermeture_variantes": "aucune"})),
                  "pC5_sansZ": lambda: (CONFIGURATIONS["pC5"](), M8.SPEC.update({"fermeture_variantes": "aucune"}))}


def _mecanismes_plus(*noms):
    M8.SPEC["mecanismes"] = tuple(M8.SPEC["mecanismes"]) + tuple(n for n in noms if n not in M8.SPEC["mecanismes"])
    for n in noms:
        if n == "capital_v1":
            import m44_capital  # noqa : enregistrement du mécanisme
        if n == "metiers_v1":
            import m45_metiers_coeur  # noqa


def _m44(**kw):
    import m44_capital as M44
    M44.PARAMS.update(kw)


def _m40(**kw):
    import m40_commerce as M40
    M40.PARAMS.update(kw)


def _mecanismes(*noms):
    """Consolidation C : importe les modules de mécanismes (enregistrement dans M8.MECANISMES) et les active."""
    import m40_commerce, m41_travail, m42_finance  # noqa: F401
    M8.SPEC["mecanismes"] = tuple(noms)


class Environnement:
    """Modèle + exogènes de référence calibrées (cache disque de m8_reference). Construit une seule fois par
    (configuration, convention de dépense, base, horizon)."""

    def __init__(self, conf, convention, mod, R, fin):
        self.conf, self.convention, self.mod, self.R, self.fin = conf, convention, mod, R, fin
        self.annees = list(R["trajectoire"].index)
        self.reference = R["trajectoire"]               # trajectoire R0 (sans règle)
        self.spec = dict(M8.SPEC)
        self.sigma = E.SIGMA_TRAVAIL
        self.phillips = E.PHILLIPS                        # refonte v2 : pente de la courbe de salaire de l'environnement

    @classmethod
    def charger(cls, conf="p4", convention="part_constante", base=2022, fin=2047):
        M8.configurer_v08()
        M8.SPEC.pop("dette_lambda", None)               # p10 : options du chantier B remises à leur défaut
        RF.OAT_LOT1_HISTORIQUE = RF.TAUX_COURT_OBSERVE = RF.POSTES_2026_PROLONGES = False
        R9.PART_REGIMES_POINTS = 0.0
        RF.CALAGE_EXPORT_PROJECTION = True
        RF.ELAST_COMMERCE = 1.5
        RF.PRODUCTIVITE_COMPOSITION = False
        RF.PRODUCTIVITE_LT = 0.7
        import m40_commerce as M40
        M40.PARAMS.clear(); M40.PARAMS.update(M40.PARAMS_DEFAUT)
        import m44_capital as M44
        M44.PARAMS.clear(); M44.PARAMS.update(M44.PARAMS_DEFAUT)
        for _k, _v in R9.DEFAUTS_OPTIONS_P.items():         # chantier P : options de M9 à leur défaut
            setattr(R9, _k, _v)
        E.PHILLIPS = E.PHILLIPS_V12
        RF.TRAJECTOIRE_OAT = "gel"
        RF.VIEILLISSEMENT_REFERENCE = False
        CONFIGURATIONS[conf]()
        mod = M8.Modele(base)
        R = RF.compte_reference(mod, range(base + 1, fin + 1), journal=lambda *a: None, convention=convention)
        env = cls(conf, convention, mod, R, fin)
        RF.TRAJECTOIRE_OAT = "gel"                       # lot 1 : l'option n'agit que sur le calibrage (pas de fuite)
        RF.VIEILLISSEMENT_REFERENCE = False
        RF.OAT_LOT1_HISTORIQUE = RF.TAUX_COURT_OBSERVE = RF.POSTES_2026_PROLONGES = False
        if conf in ("p5", "p5_beta044", "p5x", "p5x_cap", "p5abs", "p6", "p7", "p8", "p9", "p10", "p11", "p12", "p13",
                    "pZ0", "pZb05", "pZb1", "pZr05", "pC1", "pC2", "pC3", "pC4", "pC5", "pC5x", "pD1_p13", "pD1_ecart", "pD1_aucune", "pD2", "pD3_25", "pD3_50", "pE1", "pE1_p0", "pE1_phi0", "pE1_phi50", "pE1_sansZ", "pC5_sansZ", "pE2", "pE2_dm", "pE2_m135", "pE2_sansZ", "pE3", "pE3_r10", "pE3_r35", "pE3_sansZ", "pE4", "pE5", "pE5_r10", "pE5_r35", "pE5_sansZ", "pE6", "pE6_r10", "pE6_r35", "pE6_sansZ", "pE7", "pE7_r10", "pE7_r35", "pE7_sansZ", "pE8", "pE8_r10", "pE8_r35", "pE8_sansZ", "pE8_zk", "pE8_zf", "pF1", "pF1_hc", "pF1_r10", "pF1_r35", "pF2", "pF2_cong", "pF3", "pF4", "pF5", "pG1", "pG1_r10", "pG1_r35", "pG2", "pG2_r10", "pG2_r35", "pG2_zf", "pG2_r10_zf", "pG2_r35_zf", "pG2_phi0", "pG2_b", "pG2_r35_b", "pG2_kbas", "pG2_khaut", "pG2_com", "pH1", "pAC1", "pH2", "pH1_b", "pH2_b", "pG2_comh2", "pG2_comb2", "pG2_p10", "pG2_comh", "pG2_comb", "pF3_r10", "pF3_r35", "pF3_zf", "pF3_r35_zf", "pF3_r10_zf", "pF3_phi0", "pF3_r35_phi0"):
            # refonte v2 : la référence garde sa fermeture calibrée ; les variantes se ferment sur l'écart de chômage au
            # chômage structurel endogène, en écart à la référence (M8 : Exogenes.fermeture_ecart), sans anticipation θ
            env.R = copy.deepcopy(env.R)
            env.R["exogenes"].fermeture_ecart = RHO_CONF.get(conf, RHO_V2)   # Z1 : pZr05 = ρ / 2 ; D5 : pE3 = 0,20
            env.R["exogenes"].retention_seniors = RETENTION_SENIORS_V2 and conf != "p5abs"
            # V2-04 : valeur ajoutée des seniors maintenus comptée dans le PIB (productivité relative, M31.RETRAITE)
            import m31_marche_travail as M31
            env.R["exogenes"].va_seniors = (VA_SENIORS_CONF.get(conf, M31.RETRAITE["va_seniors"])) if conf != "p5abs" else None
            if conf == "pF1_hc":
                # lot 2 : ralentissement de l'effet de composition du travail (renouvellement des générations, M36)
                # appliqué à la productivité de référence au-delà de 2025 (écart à la tendance, points de log par an)
                import m36_competences as M36
                qt = M36.qualite_travail().contribution_productivite_pct
                env.R["exogenes"].productivite = pd.Series({a: (-(float(qt[2025]) - float(qt[a])) / 100 if a > 2025 and a in qt.index else 0.0)
                                                            for a in range(2023, 2048)})
        if conf in ("p5x", "p5x_cap"):
            # refonte v2 (V2-01) : fermeture EXPLICITE, sans supplément Z : élasticités-prix du commerce relevées
            # (exportations −1,0 ; importations 0,6 à long terme) [L, sensibilité : estimations de M7 −0,59 et 0,16],
            # effet des tensions sur les importations (μ = 1) [H] et pente des prix sur l'écart de production ×2 [H] ;
            # à utiliser avec la règle de la BCE (regime(..., monetaire="bce")). Les équations modifiées s'appliquent dès
            # 2026 : la trajectoire de référence diffère légèrement de p5 au-delà de l'horizon observé.
            ex = env.R["exogenes"]
            ex.fermeture_ecart = 0.0
            pe = mod.eq["exportations"].res.params.copy()
            if P5X_ELAST_X is not None:
                pe["dlprel"] = P5X_ELAST_X
            pm = mod.eq["importations"].res.params.copy(); pm["lprel_1"] = -P5X_ELAST_M * -pm["lm_1"]
            ex.parametres_alternatifs = {"debut": 2026, "params": {"exportations": pe, "importations": pm}}
            if conf == "p5x_cap":
                # exploratoire (court terme) : tensions de capacité sur les importations et pente des prix ×2 [H]
                ex.mu_import, ex.kappa_prix = P5X_MU_IMPORT, 2 * M8.KAPPA_PRIX
        return env

    def reference_monetaire(self, taux_court_reference="observe") -> pd.DataFrame:
        """Trajectoire R0 à taux exogènes (même trajectoire exogène du taux directeur) : base des écarts auxquels réagissent
        la BCE et la prime souveraine. Mise en cache (une simulation)."""
        cle = "_refmon_" + taux_court_reference
        if not hasattr(self, cle):
            reg = Regime(monetaire=ReglesMonetaire(taux_court_reference=taux_court_reference), nom="R0")
            setattr(self, cle, simuler(self, reg)["trajectoire"])
        return getattr(self, cle)

    def activer(self):
        """Rétablit la configuration du modèle de l'environnement (SPEC, σ) avant toute simulation."""
        M8.SPEC.update({**M8.SPEC_DEFAUTS_V2, **self.spec})   # refonte v2 : interrupteurs v2 remis à leur défaut
        E.SIGMA_TRAVAIL = self.sigma
        E.PHILLIPS = self.phillips

    def empreinte(self) -> str:
        spec = {k: v for k, v in self.spec.items() if not (k in M8.SPEC_DEFAUTS_V2 and v == M8.SPEC_DEFAUTS_V2[k])}   # refonte v2
        if self.phillips != E.PHILLIPS_V12:
            spec = {**spec, "phillips": self.phillips}
        return hashlib.sha1(json.dumps([self.conf, self.convention, spec, self.sigma, self.R["empreinte"]], sort_keys=True,
                                       default=str).encode()).hexdigest()[:12]


# ---------------------------------------------------------------------------------- application de la règle budgétaire
class AppliqueurBudgetaire:
    """Calcule (mode règle) ou impose (mode figé) l'effort e_t et le traduit en mesures sur les leviers de M8.
    Enregistre pour chaque année : effort ex ante total et par instrument, cible, solde stabilisant."""

    def __init__(self, regle: RegleBudgetaire, mod, effort_impose: dict | None = None,
                 objectif: "ObjectifBudgetaire | None" = None):
        self.r, self.mod = regle, mod
        self.effort_impose = effort_impose
        self.obj, self.e_obj = objectif, {}
        self.e = {}
        self.journal = {}
        B = mod.B
        # part de la consommation publique dans le PIB, aux prix courants de l'année de base (comptes nationaux). Une
        # première version rapportait la consommation publique du TES à la VA aux prix de base (0,30 au lieu de 0,24) :
        # l'effort réalisé par cet instrument était sous-estimé d'un cinquième (corrigé, test d'effort ex ante).
        self.part_g = float(mod.macro.g_cp[B] / mod.macro.pib_cp[B])
        self.part_d2 = float(mod.apu.d2rec[B] / mod.macro.pib_cp[B])
        self.part_c = float(mod.macro.c_cp[B] / mod.macro.pib_cp[B])
        self._g0 = None

    def _regle_or_D(self, t, res):
        """Règle d'or D : C1 plafond européen de dépenses nettes, C2 solde courant net ajusté du cycle, C3 frein à la
        dette. Réaction : Δe = d_reaction × écart de la contrainte la plus serrée (année t − 1), borné à ±d_plafond_effort,
        effort ≥ 0 ; pas de durcissement en récession (PIB réel en baisse ou écart de production dégradé de plus d'un
        point). Informations de l'année t − 1 uniquement."""
        r = self.r
        h = pd.DataFrame(res).set_index("annee")
        e_prec = self.e.get(t - 1, 0.0)
        if t - 2 not in h.index:
            return e_prec, {}
        st = self.__dict__.setdefault("_rd", {"K": None, "DN0": None, "F": 0.0, "plafond": None})
        a = t - 1
        y = h.loc[a]
        pibn = float(y.pib_nominal)
        sup = getattr(self, "_fbcf_sup", None)
        fbcf = (r.d_fbcf_pib + float(sup.get(a, 0.0) if sup is not None else 0.0)) / 100 * pibn
        p_idx = float(y.pc)
        if st["K"] is None:                                  # K initial (année de base des écarts) : CCF/FBCF = 0,86
            st["K"] = r.d_ccf_fbcf * fbcf / r.d_delta_kg / p_idx
        ccf = r.d_delta_kg * st["K"] * p_idx
        st["K"] = (1 - r.d_delta_kg) * st["K"] + fbcf / p_idx
        scn = float(y.solde_pib) + 100 * (fbcf - ccf) / pibn
        scn_aj = scn - r.epsilon * float(y.ecart_production)
        # C1 : dépenses nettes = dépenses hors intérêts − mesures nouvelles en recettes (écart du taux de prélèvement à
        # celui de la référence sans règle) [H]
        tp = 100 * float(y.recettes) / pibn
        tp_ref = float((r.d_recettes_ref or {}).get(a, tp)) if r.d_recettes_ref is not None else tp
        dn = float(y.depenses - y.interets) - (tp - tp_ref) / 100 * pibn
        if st["DN0"] is None:
            st["DN0"] = (a, dn)
            st["plafond"] = dn
        else:
            if a <= 2031:
                c = r.d_plafonds_ue.get(a, 1.1) / 100
            else:
                g_pot = np.log(h.pib_potentiel[a] / h.pib_potentiel[a - 1]) + np.log(h.pc[a] / h.pc[a - 1])
                c = float(np.exp(g_pot) - 1) - (r.d_marge_dette / 100 if float(y.dette_pib) > 90 else 0.0)
            st["plafond"] *= (1 + c)
        ecart_c1 = 100 * (dn - st["plafond"]) / pibn          # > 0 : dépassement (points de PIB)
        # C3 : frein (à partir de 2031)
        if a >= 2031 and a - 3 in h.index and float(h.dette_pib[a]) >= float(h.dette_pib[a - 3]):
            st["F"] = min(st["F"] + r.d_frein, r.d_frein_max)
        cible = st.setdefault("scn0", scn_aj)
        cible_c2 = min(st["scn0"] + r.d_amelioration * (a - (r.debut - 1)), 0.0) + st["F"]
        ecart_c2 = cible_c2 - scn_aj
        active = "C1" if ecart_c1 >= ecart_c2 else ("C3 frein" if st["F"] > 0 else "C2")
        ecart = max(ecart_c1, ecart_c2)
        de = float(np.clip(r.d_reaction * ecart, -r.d_plafond_effort, r.d_plafond_effort))
        # Lot 2 (déc. 2026) : clause de récession réservée aux chocs CONJONCTURELS. Une baisse du PIB réel due à une
        # baisse du potentiel (dégradation structurelle) ne déclenche plus la clause : il faut que l'écart de production
        # se dégrade de plus d'un point, ou que le PIB baisse avec un écart de production inférieur à −1 point. La clause
        # dure au plus d_clause_max années consécutives et l'effort non réalisé est reporté (rattrapé sur 3 ans ensuite).
        gap_a = float(h.ecart_production[a]); gap_p = float(h.ecart_production[a - 1]) if a - 1 in h.index else gap_a
        conj = (gap_a - gap_p < -1.0) or ((a - 1 in h.index) and float(h.pib[a]) < float(h.pib[a - 1]) and gap_a < -1.0)
        if r.d_clause_ancienne:
            conj = (a - 1 in h.index) and (float(h.pib[a]) < float(h.pib[a - 1]) or gap_a - gap_p < -1.0)
        # Lot 2 (audit E, 10 déc.) : la règle est intégrale (l'effort réagit au niveau de l'écart à la contrainte) : une
        # année de clause est rattrapée d'elle-même ensuite ; le report explicite faisait double compte (E-A4) et se
        # perdait à l'écrêtement (E-A2, E-A3). Il n'est gardé qu'en option (d_report). La clause dure au plus
        # d_clause_max années consécutives, puis ne peut se réarmer qu'après d_clause_repos années hors clause (E-A1 :
        # sinon l'effort, qui creuse lui-même l'écart de production, réarmait la clause une année sur trois).
        st.setdefault("report", 0.0); st.setdefault("n_clause", 0); st.setdefault("repos", 0)
        recession = conj and st["n_clause"] < r.d_clause_max and st["repos"] == 0 and de > 0
        if recession:
            st["report"] += de if (r.d_report and not r.d_clause_ancienne) else 0.0
            st["n_clause"] += 1
            de = 0.0
        else:
            if st["n_clause"] > 0:
                st["repos"] = r.d_clause_repos
            elif st["repos"] > 0:
                st["repos"] -= 1
            st["n_clause"] = 0
            if st["report"] > 0 and not conj:
                if not st.get("report_init"):
                    st["report_init"] = st["report"]
                rattr = min(st["report"], st["report_init"] / 3)
                de_new = min(de + rattr, r.d_plafond_effort) if de >= 0 else de + rattr
                st["report"] -= de_new - de                     # seulement ce qui a été effectivement rattrapé
                de = de_new
                if st["report"] <= 1e-9:
                    st["report"], st["report_init"] = 0.0, None
        e = max(e_prec + de, 0.0)
        if r.d_effort_max is not None:
            e = min(e, r.d_effort_max)
        return e, {"contrainte_active": active, "ecart_c1": ecart_c1, "ecart_c2": ecart_c2, "scn_ajuste": scn_aj,
                   "cible_c2": cible_c2, "frein": st["F"], "ccf_pib": 100 * ccf / pibn, "recession": recession,
                   "report_effort": st.get("report", 0.0),
                   "delta_effort": e - e_prec}

    def _calculer(self, t, res):
        r = self.r
        if r.type == "aucune" or t < r.debut:
            return 0.0, {}
        if r.type == "regle_or_D":
            return self._regle_or_D(t, res)
        h = pd.DataFrame(res).set_index("annee")
        if t - 1 not in h.index or t - 3 not in h.index:
            return self.e.get(t - 1, 0.0), {}
        y = h.loc[t - 1]
        d = float(y.dette_pib)
        sp = float(y.solde_pib + 100 * y.interets / y.pib_nominal)          # solde primaire
        s = sp - r.epsilon * float(y.ecart_production)                     # ajusté du cycle
        a = [t - 3, t - 2, t - 1]
        rbar = float(np.mean([h.loc[x, "taux_apparent"] for x in a])) / 100
        gpot = [np.log(h.loc[x, "pib_potentiel"] / h.loc[x - 1, "pib_potentiel"]) + np.log(h.loc[x, "pc"] / h.loc[x - 1, "pc"])
                for x in a if x - 1 in h.index]
        gbar = float(np.exp(np.mean(gpot)) - 1) if gpot else 0.0
        sbar = (rbar - gbar) / (1 + gbar) * d
        cible = sbar + (r.beta * (d - r.dette_cible) if r.type == "ajustement" else 0.0)
        plancher = -r.plafond if r.symetrique else 0.0
        de = float(np.clip(r.alpha * (cible - s), plancher, r.plafond))
        suspendu = float(y.ecart_production) < -r.ecart_suspension
        if suspendu:
            de = 0.0
        e = max(self.e.get(t - 1, 0.0) + de, 0.0) if not r.symetrique else self.e.get(t - 1, 0.0) + de
        return e, {"dette_t_1": d, "solde_primaire_ajuste_t_1": s, "r_bar": 100 * rbar, "g_bar": 100 * gbar,
                   "solde_stabilisant": sbar, "cible": cible, "delta_effort": e - self.e.get(t - 1, 0.0), "suspendu": suspendu}

    def _objectif(self, t, res):
        o = self.obj
        if t < o.debut or not res:
            return 0.0
        h = pd.DataFrame(res).set_index("annee")
        if t - 1 not in h.index:
            return self.e_obj.get(t - 1, 0.0)
        c = o.cible(t)
        if c is None:
            return self.e_obj.get(t - 1, 0.0)
        de = float(np.clip(o.alpha * (c - float(h.loc[t - 1, "solde_pib"])), -o.plafond, o.plafond))
        return self.e_obj.get(t - 1, 0.0) + de

    def __call__(self, mod, ex, t, res):
        if self._g0 is None:
            self._g0 = ex.conso_publique.copy()
            self._fbcf_sup = getattr(ex, "fbcf_apu_pib_supplement", None)   # investissement public additionnel (pt PIB)
        if self.effort_impose is not None:
            e, info = float(self.effort_impose.get(t, 0.0)), {"impose": True}
        else:
            e, info = self._calculer(t, res)
        self.e[t] = e
        p = self.r.parts
        ins = {k: e * p.get(k, 0.0) for k in INSTRUMENTS}
        eo = self._objectif(t, res) if self.obj is not None else 0.0
        if self.obj is not None:
            self.e_obj[t] = eo
            for k in INSTRUMENTS:
                ins[k] += eo * self.obj.parts.get(k, 0.0)
        self.journal[t] = {"effort": e, "effort_objectif": eo, **{f"effort_{k}": v for k, v in ins.items()}, **info}
        if e == 0.0 and eo == 0.0 and not self.e.get(t - 1) and not self.e_obj.get(t - 1):
            return
        B = mod.B
        pibB = float(mod.macro.pib_cp[B])
        # 1. consommation publique (volume) : −x points de PIB, à part de la consommation publique de base
        ex.conso_publique[t] = float(self._g0[t]) * (1 - ins["conso_publique"] / 100 / self.part_g)
        # 2. prestations (M€ courants) : −x points du PIB nominal de l'année précédente
        pibn_1 = float(pd.DataFrame(res).set_index("annee").pib_nominal.get(t - 1, pibB)) if res else pibB
        aj = ex.ajust_prestations.copy() if ex.ajust_prestations is not None else pd.Series(dtype=float)
        base_aj = self._aj0.get(t, 0.0) if hasattr(self, "_aj0") else None
        if base_aj is None:
            self._aj0 = {k: float(v) for k, v in aj.items()}
            base_aj = self._aj0.get(t, 0.0)
        aj[t] = base_aj - ins["prestations"] / 100 * pibn_1
        ex.ajust_prestations = aj.sort_index()
        # 3. impôts des ménages : points de PIB (mécanisme `impots_menages_pib` de M8)
        niv = ex.niveaux if ex.niveaux is not None else {}
        if not hasattr(self, "_niv0"):
            self._niv0 = {k: (v.copy() if isinstance(v, pd.Series) else v) for k, v in niv.items()}
        def poser(cle, val):
            s0 = self._niv0.get(cle)
            base = float(s0.get(t, 0.0)) if isinstance(s0, pd.Series) else 0.0
            s = niv.get(cle)
            s = (s.copy() if isinstance(s, pd.Series) else pd.Series(dtype=float))
            s[t] = base + val
            niv[cle] = s.sort_index()
        poser("impots_menages_pib", ins["impots_menages"])
        # 4. impôts sur les produits : variation relative des recettes, répercussion de 90 % sur les prix à la consommation
        poser("impots_produits", ins["impots_produits"] / 100 / self.part_d2)
        poser("prix_conso", 0.9 * ins["impots_produits"] / 100 / self.part_c)
        ex.niveaux = niv
        # 5. investissement public (L2-F1) : −x points du PIB de base en volume, demande et stock de capital public (M44)
        if ins.get("investissement_public"):
            if not hasattr(self, "_ai0"):
                self._ai0 = ex.autres_investissements.copy()
            coupe = ins["investissement_public"] / 100 * pibB
            ex.autres_investissements = ex.autres_investissements.copy()
            ex.autres_investissements[t] = float(self._ai0[t]) - coupe
            c0 = dict(getattr(ex, "coupe_investissement_public", None) or {})
            c0[t] = coupe
            ex.coupe_investissement_public = c0


# --------------------------------------------------------------------------------------------------------- simulation
def _appliquer_parametres(jeu: str, ex):
    p = JEUX_PARAMETRES[jeu]
    sauv = (E.PHILLIPS,)
    if "phillips" in p:
        E.PHILLIPS = sauv[0] * p["phillips"]
    if "kappa_prix" in p:
        ex.kappa_prix = M8.KAPPA_PRIX * p["kappa_prix"]
    if "fermeture_rho" in p:
        if getattr(ex, "fermeture_ecart", None) is not None:
            # refonte v2 : les jeux « fermeture lente / rapide » portent sur la fermeture des variantes (rapport au 0,2 central
            # de la v1.2), la référence calibrée n'est pas modifiée
            ex.fermeture_ecart = ex.fermeture_ecart * p["fermeture_rho"] / M8.RHO_DEFAUT
        else:
            ex.fermeture_offre = p["fermeture_rho"]
    if "fermeture_mode" in p and getattr(ex, "fermeture_ecart", None) is None:
        ex.fermeture_mode = p["fermeture_mode"]
    return sauv


# Variantes d'environnement appliquées après calibration (hypothèses exogènes alternatives, sans recalibration). À
# n'utiliser que si l'écart induit aux cibles de calage est négligeable (vérifié dans phase5/audit_taux_composition.py).
def _taux_court_observe():
    """Euribor 3 mois (Eurostat irt_st_m, zone euro) : moyenne mensuelle de 2026 (janvier-octobre) et dernier mois
    observé (octobre 2026), maintenu ensuite — même convention que l'OAT dans la référence."""
    from telechargement import telecharger
    f = telecharger("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/irt_st_m?geo=EA&int_rt=IRT_M3"
                    "&sinceTimePeriod=2025-01&format=JSON&lang=en", "eurostat_irt_st_m_EA_2026_11.json")
    d = json.loads(f.read_text())
    inv = {i: k for k, i in d["dimension"]["time"]["category"]["index"].items()}
    obs = sorted((inv[int(k)], float(v)) for k, v in d["value"].items())
    m26 = [v for k, v in obs if k.startswith("2026")]
    return float(np.mean(m26)), obs[-1]


def variante_taux_court_observe(debut=2026):
    """Corrige le taux court de la référence : M8 le déduisait du taux long moins l'écart moyen 2018-2022 (0,76 pt),
    soit 4,13 % avec l'OAT à 4,89 %, contre 2,63 % observé (Euribor 3 mois, octobre 2026)."""
    moy26, (mois, dernier) = _taux_court_observe()
    import m17_dette as D
    _lt, st = D.taux_observes()

    def f(mod, ex):
        idx = sorted(set(ex.taux_long.index))
        ex.taux_court = pd.Series({t: (float(st[t]) if t in st.index and t < debut else (moy26 if t == 2026 else dernier)) for t in idx})
    f.description = f"taux court observé (2026 : {moy26:.2f} %, puis {dernier:.2f} %, {mois}) à partir de {debut}"
    return f


def variante_oat(cible=3.82, debut=2027, fin_convergence=2029, avec=None):
    """OAT convergeant linéairement de son niveau de 2026 vers `cible` (défaut : moyenne des 12 derniers mois observés,
    novembre 2025-octobre 2026) entre `debut` et `fin_convergence`, constante ensuite. `avec` : variante appliquée avant."""
    def f(mod, ex):
        if avec is not None:
            avec(mod, ex)
        tl = ex.taux_long.copy().astype(float)
        x0 = float(tl[debut - 1])
        for t in tl.index:
            if t >= debut:
                k = min(1.0, (t - debut + 1) / (fin_convergence - debut + 1))
                tl[t] = x0 + k * (cible - x0)
        ex.taux_long = tl
    f.description = f"OAT vers {cible} % en {fin_convergence}"
    return f


def simuler(env: Environnement, reg: Regime, prog: Programme = PROGRAMME_NUL, effort_impose: dict | None = None,
            variante_env=None, objectif: "ObjectifBudgetaire | None" = None, ref_traj: pd.DataFrame | None = None) -> dict:
    """Une simulation (E, R, P). Ne recalibre jamais l'environnement. Renvoie la trajectoire (avec colonnes « imposé »
    et « produit »), l'effort budgétaire et la durée. `variante_env` : hypothèse exogène alternative (fonction)."""
    t0 = time.time()
    with configuration_active(env):
        return _simuler(env, reg, prog, effort_impose, variante_env, objectif, ref_traj, t0)


@contextlib.contextmanager
def configuration_active(env):
    """Lot 0 (déc. 2026) : active la configuration de l'environnement (SPEC, σ, pente de Phillips) le temps d'une
    simulation, puis rétablit l'état global antérieur, même en cas d'exception. Deux environnements chargés dans le même
    processus ne peuvent donc plus s'influencer par l'état global des modules M8 et M7 (cf. incident « marche_travail »,
    commit eca8975). La configuration propre à l'environnement reste dans `env.spec`, `env.sigma`, `env.phillips`."""
    sauv = (dict(M8.SPEC), E.SIGMA_TRAVAIL, E.PHILLIPS)
    try:
        env.activer()
        yield env
    finally:
        M8.SPEC.clear()
        M8.SPEC.update(sauv[0])
        E.SIGMA_TRAVAIL, E.PHILLIPS = sauv[1], sauv[2]


def _simuler(env, reg, prog, effort_impose, variante_env, objectif, ref_traj, t0):
    ex = copy.deepcopy(env.R["exogenes"])
    if variante_env is not None:
        variante_env(env.mod, ex)
    # base des taux pour le régime monétaire : exogènes de l'environnement APRÈS la variante d'environnement (sinon une
    # variante de taux, par exemple `variante_oat`, serait écrasée par l'appliqueur monétaire à partir de 2027 —
    # défaut corrigé lors de la finalisation, 2026-11-24)
    ex_taux = copy.deepcopy(ex) if variante_env is not None else env.R["exogenes"]
    if prog.appliquer is not None:
        prog.appliquer(env.mod, ex)
    sauv = _appliquer_parametres(reg.parametres, ex)
    if getattr(ex, "fermeture_ecart", None) is not None and ref_traj is not None:
        # refonte v2 : trajectoire de référence du même régime (fermeture en écart)
        cs0 = env.R["exogenes"].chomage_structurel
        ex.z_reference = ref_traj.supplement_demande_fermeture.to_dict()
        ex.u_reference = ref_traj.chomage.to_dict()
        if "emploi_non_marchand" in ref_traj:
            ex.nnm_reference = ref_traj.emploi_non_marchand.to_dict()
            if "stock_capital_public" in ref_traj:
                ex.capital_reference = {int(t): {"kg": float(r.stock_capital_public), "kr": float(r.stock_rd),
                                                 "ke": float(r.stock_enseignement), "y": float(r.y_vol_capital)}
                                        for t, r in ref_traj.iterrows() if r.stock_capital_public == r.stock_capital_public}
        ex.ustar_reference = {int(t): float(cs0.get(t, cs0.iloc[-1])) for t in ref_traj.index}
        ex.u_reference[env.mod.B] = float(env.mod.macro.chomage[env.mod.B])
        ex.ustar_reference[env.mod.B] = float(cs0.get(env.mod.B, cs0.iloc[0]))
        if PROGRESSIVITE_V2 and "fp_base_ir_reelle_actif" in ref_traj:
            ex.base_ir_reference = ref_traj.fp_base_ir_reelle_actif.to_dict()
    if (ref_traj is not None and env.spec.get("regle_autres_depenses", "pib_nominal") != "pib_nominal"
            and getattr(ex, "_ancrage_fp", None) is None):
        # architecture C1 : les règles d'indexation alternatives s'appliquent en écart à la référence de la variante
        ex._ancrage_fp = ref_traj
    comp = {k: v for k, v in reg.structurels.items() if STRUCTURELS[k][0] == "comportements"}
    if comp:
        ex.comportements = {**(ex.comportements or {}), **comp}
    soc = {k: v for k, v in reg.structurels.items() if STRUCTURELS[k][0] == "societes"}
    if soc:
        ex.variante_societes = {**(ex.variante_societes or {}), **soc}
    app = AppliqueurBudgetaire(reg.budgetaire, env.mod, effort_impose, objectif)
    m = reg.monetaire
    besoin_ref = m.type == "bce" or m.prime == "ecart_reference"
    ref_m = env.reference_monetaire(m.taux_court_reference) if besoin_ref else None
    mon = AppliqueurMonetaire(m, env.mod, ex_taux, ref_m)

    def crochet(mod, ex_, t, res):
        mon(mod, ex_, t, res)
        app(mod, ex_, t, res)
    ex.regime_hook = crochet
    try:
        r = env.mod.simuler(env.annees, ex)
    finally:
        E.PHILLIPS = sauv[0]
    j = pd.DataFrame(app.journal).T.reindex(r.index)
    for k in ["effort", "effort_objectif"] + [f"effort_{i}" for i in INSTRUMENTS]:
        r["impose_" + k] = j[k].astype(float).fillna(0.0) if k in j else 0.0
    r["solde_primaire_pib"] = r.solde_pib + 100 * r.interets / r.pib_nominal
    jm = pd.DataFrame(mon.journal).T.reindex(r.index)
    for k in ("taux_directeur", "ecart_directeur", "ecart_bund", "ecart_souverain", "oat", "ecart_credit_menages", "ecart_credit_entreprises"):
        r["mon_" + k] = jm[k].astype(float) if k in jm else np.nan
    return {"trajectoire": r, "effort": dict(app.e), "effort_objectif": dict(app.e_obj), "journal": app.journal,
            "duree_s": time.time() - t0,
            "regime": reg.description(), "programme": prog.nom, "environnement": env.empreinte()}


def simuler_objectif(env: Environnement, reg: Regime, prog: Programme, objectif: "ObjectifBudgetaire", passes: int = 3,
                     effort_impose: dict | None = None, variante_env=None, ref_traj=None) -> dict:
    """Lecture B : programme + effort supplémentaire pour suivre la trajectoire cible. Les cibles internes sont
    corrigées à chaque passe de l'écart réalisé (anticipation parfaite de la dérive par le gouvernement [H]).
    Renvoie la dernière simulation, avec les cibles annoncées et l'écart final par année."""
    obj = copy.deepcopy(objectif)
    fin = max(env.annees)
    annonce = {t: objectif.cible(t) for t in range(objectif.debut, fin + 1)}
    obj.cibles = dict(annonce)
    for _ in range(passes):
        out = simuler(env, reg, prog, effort_impose=effort_impose, variante_env=variante_env, objectif=obj, ref_traj=ref_traj)
        tr = out["trajectoire"]
        obj.cibles = {t: obj.cibles[t] + (annonce[t] - float(tr.solde_pib[t])) for t in annonce}
    out["cibles_annoncees"] = annonce
    out["ecart_cible"] = {t: float(out["trajectoire"].solde_pib[t]) - annonce[t] for t in annonce}
    return out


def evaluer(env: Environnement, reg: Regime, prog: Programme, ref: dict | None = None, variante_env=None,
            objectif: "ObjectifBudgetaire | None" = None) -> dict:
    """Effet d'un programme dans un régime : Y(E, R, P) − Y(E, R, ∅). Règle figée : l'effort de la référence (E, R, ∅)
    est imposé à la simulation avec programme. Renvoie référence, variante et écarts."""
    ref = ref or simuler(env, reg, variante_env=variante_env)
    impose = ref["effort"] if reg.budgetaire.mode == "figee" else None
    if objectif is None:
        var = simuler(env, reg, prog, effort_impose=impose, variante_env=variante_env, ref_traj=ref["trajectoire"])
    else:
        var = simuler_objectif(env, reg, prog, objectif, effort_impose=impose, variante_env=variante_env, ref_traj=ref["trajectoire"])
    a, b = var["trajectoire"], ref["trajectoire"]
    ecart = pd.DataFrame({
        "PIB (%)": 100 * np.log(a.pib / b.pib), "emploi (milliers)": a.emploi - b.emploi, "chômage (pt)": a.chomage - b.chomage,
        "prix (%)": 100 * np.log(a.pc / b.pc), "solde (pt PIB)": a.solde_pib - b.solde_pib, "dette (pt PIB)": a.dette_pib - b.dette_pib,
        "effort imposé (pt PIB)": a.impose_effort - b.impose_effort,
        "effort objectif (pt PIB)": a.impose_effort_objectif - b.impose_effort_objectif})
    return {"reference": ref, "variante": var, "ecart": ecart}


# ------------------------------------------------------------------------------------------- robustesse (lot 5.3)
REGIMES_ROBUSTESSE = {
    "principal (R2 figé, taux exogènes, central)": dict(code="R2"),
    "sans règle budgétaire (R0)": dict(code="R0"),
    "stabilisation (R1)": dict(code="R1"),
    "R2 active symétrique": dict(code="R2_sym", mode="active"),
    "R2 + BCE et prime": dict(code="R2", monetaire="bce"),
    "R2, ancrage faible": dict(code="R2", parametres="ancrage_faible"),
    "R2, ancrage fort": dict(code="R2", parametres="ancrage_fort"),
    "R2, fermeture lente": dict(code="R2", parametres="fermeture_lente"),
    "R2, fermeture rapide": dict(code="R2", parametres="fermeture_rapide"),
    "R2, fermeture sur le chômage": dict(code="R2", parametres="fermeture_chomage"),
}


def robustesse(env: Environnement, prog: Programme, horizons=(5, 15), debut=2027, regimes: dict | None = None) -> pd.DataFrame:
    """Tableau de robustesse d'un programme : effet (programme − référence du même régime) dans chaque régime, aux
    horizons donnés (années après `debut`). Les paramètres structurels qui exigent un autre environnement (σ, équation
    des prix de VA) ne sont pas couverts ici (environnements distincts, à calibrer une fois)."""
    regimes = regimes or REGIMES_ROBUSTESSE
    rows = {}
    for nom, k in regimes.items():
        kk = dict(k); code = kk.pop("code")
        e = evaluer(env, regime(code, **kk), prog)
        ec = e["ecart"]
        for h in horizons:
            t = debut + h - 1
            rows[(nom, h)] = ec.loc[t].to_dict()
    df = pd.DataFrame(rows).T
    df.index.names = ["régime", "horizon"]
    return df


def sensibilite_structurelle(env: Environnement, prog: Programme, noms=None, horizons=(5, 10, 20), code="R2", debut=2027,
                             monetaire_si_besoin: dict | str = None) -> pd.DataFrame:
    """Effet d'un programme (régime principal) quand un paramètre structurel prend sa valeur basse ou haute (un à un).

    Les paramètres de catégorie « monétaire » n'agissent que si les taux sont endogènes : ils sont évalués sous le
    régime monétaire `monetaire_si_besoin` (défaut : BCE et prime souveraine en écart à la référence), avec sa propre
    valeur centrale (ligne « central (monétaire) »). Correction du lot 5.3 : la première passe les évaluait à taux
    exogènes (effet nul par construction)."""
    noms = noms or list(STRUCTURELS)
    mon = monetaire_si_besoin or {"type": "bce", "prime": "ecart_reference"}
    rows = {}
    base = evaluer(env, regime(code), prog)["ecart"]
    for h in horizons:
        rows[("central", "", h)] = base.loc[debut + h - 1].to_dict()
    if any(STRUCTURELS[n][0] == "monetaire" for n in noms):
        bm = evaluer(env, regime(code, monetaire=mon), prog)["ecart"]
        for h in horizons:
            rows[("central (monétaire)", "", h)] = bm.loc[debut + h - 1].to_dict()
    for n in noms:
        cat, _c, bas, haut, *_ = STRUCTURELS[n]
        for lab, val in (("bas", bas), ("haut", haut)):
            if val is None:
                continue
            kw = {"monetaire": mon} if cat == "monetaire" else {}
            ec = evaluer(env, regime(code, structurels={n: val}, **kw), prog)["ecart"]
            for h in horizons:
                rows[(n, lab, h)] = ec.loc[debut + h - 1].to_dict()
    df = pd.DataFrame(rows).T
    df.index.names = ["paramètre", "valeur", "horizon"]
    return df
