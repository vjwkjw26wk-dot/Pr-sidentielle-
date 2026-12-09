"""Exécution d'un scénario (version 0.1).

Entrée : un scénario JSON (voir `scenarios/exemple_programme.json`) :
  {"nom", "description", "base": 2022, "horizon": 2030,
   "hypotheses": {"fermeture_offre": 0.15, "europe": true, "incertitude": 0},
   "mesures": [{"type": <clé du catalogue>, "parametres": {...}}, ...]}
Sortie : dictionnaire JSON-sérialisable : trajectoires de référence et du scénario, écarts, effets distributifs
(mesures socio-fiscales), incertitude, et la fiche de transparence (mesures, hypothèses, données, modèles, paramètres
sensibles, incertitudes, limites).
Usage : python3 -m simulateur.executer scenarios/exemple_programme.json [sortie.json]
"""
from __future__ import annotations

import copy
import hashlib
import json
import pathlib
import sys
import time

import numpy as np
import pandas as pd

RACINE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RACINE / "src"))
sys.path.insert(0, str(RACINE / "tests"))
import m8_modele as M8  # noqa: E402
from simulateur import catalogue as CAT  # noqa: E402

_MODELES = {}
FIN_REF = 2025           # dernière année observée : les montants en euros des mesures sont exprimés en euros de 2025
COUT_AGENT_PUBLIC = 56.0          # k€ par agent et par an (rémunération et cotisations, ordre de grandeur 2025)
COUT_PUBLIC_POINT_SMIC = 660.0   # M€ par point de SMIC : allègements de cotisations (400) et masse salariale publique (260), Institut Montaigne 2022
PART_SMIC_DIFFUSION = 0.11        # hausse de la masse salariale moyenne pour 1 de hausse du SMIC (diffusion comprise, hypothèse D)
RENDEMENT_POINT_TVA = 8_200.0     # M€ par point de taux normal (80 % de la TVA nette de 206 Md€ au taux de 20 %)
REPERCUSSION_TVA, PART_TAUX_NORMAL = 0.8, 0.55
RENDEMENT_EURO_TONNE = 200.0      # M€ par euro de composante carbone (ordre de grandeur)
RENDEMENT_POINT_PFU = 600.0       # M€ par point (assiette d'environ 60 Md€)
ASSIETTE_ISF, RENDEMENT_IFI = 930_000.0, 2_200.0     # M€ : patrimoine taxable au-delà du seuil (ISF 2017 revalorisé) ; IFI remplacé
RENDEMENT_SUCCESSIONS = 18_000.0  # M€ (droits de mutation à titre gratuit)
DEPENSE_ASSURANCE_CHOMAGE = 40_000.0
MASSE_POINT_INDICE = 220_000.0 * 0.85   # M€ nets pour une hausse de 100 % du point d'indice : masse indiciaire brute des trois
#                                         fonctions publiques ≈ 220 Md€ (1 % ≈ 2,2 Md€, DGAFP), nette de cotisations ≈ 85 % [H]
EFFET_CHOMAGE_STRUCTUREL = 0.1    # v0.6 (conservé pour comparaison)
# v0.7 : chômage structurel pour 10 % de variation des allocations = élasticité de la durée indemnisée (0,3, Le Barbanchon,
# Rathelot et Roulet 2019) × 10 % × part des chômeurs indemnisés (0,6) × chômage (7 %) × 0,5 (effets d'éviction entre
# demandeurs d'emploi) ≈ 0,06 point ; plage 0 à 0,13 [L]
EFFET_AC = {"basse": 0.0, "centrale": 0.063, "haute": 0.13}
# v0.7 : répercussion des variations de TVA sur les prix (part, atteinte à 60 % la première année, en totalité la deuxième) ;
# asymétrie hausse/baisse (Benzarti, Carloni, Harju et Kosonen 2020 : réaction deux fois plus forte aux hausses ; taux
# réduit de la restauration en France : 2009, baisse peu répercutée ; 2012 et 2014, hausses répercutées à 50 % et 38 %) [E étrangère/L]
REPERCUSSION_TVA_V07 = {("normal", "hausse"): 0.95, ("normal", "baisse"): 0.5, ("reduit", "hausse"): 0.5, ("reduit", "baisse"): 0.25}
PROFIL_REPERCUSSION = 0.6
# v0.7 : recherche et développement (aide publique) — additionnalité (€ de R&D privée par € d'aide ; CNEPI 2021 : 0,9 à
# 1,5 pour les PME, pas d'effet de levier pour les grandes entreprises) ; élasticité de la production au stock de R&D
# (0,03-0,15 ; revue Hall, Mairesse et Mohnen 2010) ; stock de R&D des entreprises ≈ 235 Md€ (DIRDE ≈ 1,45 % du PIB,
# dépréciation 15 %) ; délai de 2 ans [L, exploratoire]
# V7-08 (audit V7) : additionnalité centrale 0,5 (CNEPI 2021 : levier pour les PME, pas pour les grandes entreprises) ;
# l'élasticité de la littérature (0,08) porte sur la production des entreprises qui font de la R&D : appliquée au PIB
# total avec le stock de DIRDE, elle impliquait un rendement brut ≈ 100 %/an ; ramenée à un rendement social ≈ 50 %/an
# [E, Hall, Mairesse et Mohnen 2010 : 30-70 %] (élasticité équivalente au niveau du PIB 0,04)
ADDITIONNALITE_RD = {"basse": 0.3, "centrale": 0.5, "haute": 1.0}
ELAST_STOCK_RD = {"basse": 0.02, "centrale": 0.04, "haute": 0.08}
STOCK_RD_2025, DEPREC_RD, DELAI_RD = 235_000.0, 0.15, 2
# v0.7 : formation professionnelle (dépense publique) — baisse du chômage structurel par milliard dépensé durablement,
# hypothèse exploratoire fondée sur des effets modestes des programmes de formation des demandeurs d'emploi (quelques points
# de taux de retour à l'emploi) [H, exploratoire]
EFFET_FORMATION = {"basse": 0.0, "centrale": 0.02, "haute": 0.05}   # points de chômage structurel par Md€ et par an
NIVEAUX_COMPORT = {"basse": {"PSI_CHOMAGE": 0.1, "PSI_TAUX": 0.0, "ASYM_SALAIRES": 1.0, "SEMI_ELAST_IS": 0.2, "THETA_TRESORERIE": 0.0,
                             "ELAST_DELOC_ENERGIE": 0.0, "THETA_ANTICIPATION": 0.5},
                   "centrale": {},
                   "haute": {"PSI_CHOMAGE": 0.6, "PSI_TAUX": 0.5, "ASYM_SALAIRES": 0.25, "SEMI_ELAST_IS": 1.5, "THETA_TRESORERIE": 0.3,
                             "ELAST_DELOC_ENERGIE": 0.4, "THETA_ANTICIPATION": 1.0},
                   # sensibilité de la fermeture (anticipation des révisions du potentiel), document 17
                   "anticipation_faible": {"THETA_ANTICIPATION": 0.5}, "anticipation_forte": {"THETA_ANTICIPATION": 1.0}}
# v0.8 : incidence de long terme sur les salaires (part du prélèvement supportée par les salariés, via la cible de long
# terme du coût salarial ; le reste par les actionnaires et, pour les impôts de production, les consommateurs).
# IS : Fuest, Peichl, Siegloch (AER 2018), environ 50 % de l'impôt local sur les entreprises en Allemagne (négociations
# collectives fortes, entreprises peu mobiles) ; valeur centrale réduite pour l'IS français (groupes mobiles, transfert
# de bénéfices déjà représenté) [L]. Impôts de production : pas d'estimation causale française publiée sur les salaires
# (évaluations IPP 2025 et France Stratégie 2024 de la baisse de la CVAE centrées sur l'activité) [H].
# Cotisations employeurs : part transmise aux salaires à long terme ; Bozio, Breda, Grenet (2019) : transmission forte
# quand les cotisations ouvrent des droits, faible sinon ; CICE (Carbonnier, Malgouyres, Py, Urvoy 2019) : hausses de
# salaires limitées aux salariés plus qualifiés [L]. En v0.7, la correction d'erreur des salaires transmettait la
# totalité aux salaires à long terme (valeur 1).
INCIDENCE_SALAIRES = {"is": {"basse": 0.0, "centrale": 0.3, "haute": 0.5},
                      "impots_production": {"basse": 0.0, "centrale": 0.2, "haute": 0.4},
                      "cotisations": {"basse": 1.0, "centrale": 0.5, "haute": 0.2}}
DEPENSE_ASPA = 4_100.0
REPERCUSSION_IMPOTS_PRODUCTION = 0.5   # part répercutée sur les prix de la valeur ajoutée marchande (hypothèse D)
RENDEMENT_POINT_TVA_REDUITE, PART_TAUX_REDUITS = 5_000.0, 0.35
COMPENSATION_PRODUCTIVITE_HORAIRE = 0.7   # part de la baisse de durée absorbée sans embauche : productivité horaire, intensification, heures supplémentaires (35 heures : environ 350 000 emplois pour −10 % d'heures ; hypothèse D)
PART_HORS_UE, REPERCUSSION_DOUANE, RECETTE_NETTE_DOUANE = 0.45, 0.8, 0.38
PART_EXPORT_HORS_UE, ELAST_EXPORT_DOUANE = 0.40, 0.8
COUT_LOGEMENT_SOCIAL, SUBVENTION_LOGEMENT = 170.0, 0.25    # k€ par logement ; part financée par la dépense publique
ELAST_CAPITAL_PUBLIC, PART_CAPITAL_PUBLIC, DEPRECIATION_PUBLIQUE = 0.08, 0.55, 0.04
DEBUT_DEFAUT = 2028      # premier budget voté après l'élection présidentielle de 2027

# ---- v1.1 (audit scientifique de novembre 2026) : traductions corrigées, chacune avec une fourchette basse/centrale/haute.
# AUDIT est modifiable par les scripts (campagne, fourchettes) avant la traduction ; les drapeaux à False reproduisent
# exactement la version 1.0 (tests de non-régression, tests/test_audit_v11.py).
AUDIT = {"hors_apu_v11": True, "recettes_v11": True, "niveau_hors_apu": "centrale", "requalification": 0.0,
         "heures_remunerees": True, "niveau_heures": "centrale", "niveau_recettes": "centrale"}
# Investissement hors APU (pôle public bancaire) : additionnalité nette [H] — v1.0 : 100 %, signalé comme borne haute ;
# montée en charge [H] (aucun calendrier publié ; 3,3 points de PIB d'investissement supplémentaire) ; effet d'offre :
# nul au centre (investissements de transition largement substitutifs, Pisani-Ferry et Mahfouz 2023), élasticité du
# capital public (Bom et Ligthart 2014) en borne haute. « haute » = favorable à l'activité.
PART_FONCIER_LOGEMENT = 0.15        # part du coût d'un logement social hors FBCF (foncier) [H] (V7-06)
TAUX_IS_EFFECTIF_PROFITS = 0.25     # IS sur un supplément de profits (V7-05) [H, taux normal 25 %]
HORS_APU = {"additionnalite": {"basse": 0.25, "centrale": 0.5, "haute": 1.0},
            "montee": {"basse": 5, "centrale": 3, "haute": 1},
            "elasticite_offre": {"basse": 0.0, "centrale": 0.0, "haute": ELAST_CAPITAL_PUBLIC}}
# Hausse de la durée du travail rémunérée : élasticité de la production par tête à la durée [H] ; centrale = valeur de la
# v1.0 (1 − COMPENSATION_PRODUCTIVITE_HORAIRE = 0,3) ; « haute » = favorable à l'activité.
# V7-T06 : centrale relevée à 0,7 [H ; Pencavel 2015 : production proportionnelle aux heures en deçà de ≈ 49 h, E étrangère]
ELAST_PRODUCTION_HEURES = {"basse": 0.5, "centrale": 0.7, "haute": 0.9}
COUVERTURE_DUREE_TRAVAIL = 0.5   # part de l'emploi concernée par une hausse de la durée légale [H 0,35-0,65] (V7-T06)
# Recettes « ciblées » (anciennes recettes neutres) : érosion de l'assiette (part du rendement annoncé non perçue) et
# montée en charge. Patrimoine : calendrier de l'ISF de M13 (25 % puis 35 % au centre). « basse » = érosion faible
# (rendement élevé). Sources : entreprises [H, ordre de grandeur des semi-élasticités de l'assiette de l'IS, Heckemeyer et
# Overesch 2017] ; finance [L : baisse des volumes après la TTF française de 2012, Colliard et Hoffmann 2017 ;
# Capelle-Blancard et Havrylchyk 2016] ; fraude [H : rendements annoncés rarement atteints, montée progressive].
RECETTES_CIBLEES = {
    "entreprises": {"erosion": {"basse": 0.05, "centrale": 0.15, "haute": 0.40}, "montee": 1},
    "finance": {"erosion": {"basse": 0.10, "centrale": 0.30, "haute": 0.60}, "montee": 1},
    "patrimoine": {"erosion": None, "montee": 1},
    "fraude": {"erosion": {"basse": 0.0, "centrale": 0.25, "haute": 0.50}, "montee": 3},
    "ue": {"erosion": {"basse": 0.0, "centrale": 0.0, "haute": 0.0}, "montee": 1},
}


# ---- v1.2 (audit des mécanismes, 26 novembre 2026) ----------------------------------------------------------------
AUDIT.update({"smic_v12": True, "niveau_smic": "centrale", "elasticite_smic": None,
              "erosion_successions": None, "rsa_effectifs": True, "niveau_rsa": "centrale"})
# SMIC segmenté [H, ordres de grandeur DARES et Insee] : (part de l'emploi salarié, part de la masse salariale,
# diffusion d'une hausse du SMIC au salaire du groupe). Diffusion décroissante jusqu'à 2 SMIC (Goarant et Muller 2011,
# Insee ; Aeberhardt et al. 2017) ; « basse » / « haute » : profils de diffusion faible / forte.
SMIC_GROUPES = {  # groupe : (emploi, masse)
    "au SMIC (≤ 1,05)": (0.17, 0.08), "1,05 à 1,3 SMIC": (0.20, 0.14), "1,3 à 1,6 SMIC": (0.18, 0.15),
    "1,6 à 2 SMIC": (0.15, 0.15), "plus de 2 SMIC": (0.30, 0.48)}
SMIC_DIFFUSION = {"basse": (1.0, 0.25, 0.08, 0.0, 0.0), "centrale": (1.0, 0.5, 0.25, 0.1, 0.0),
                  "haute": (1.0, 0.7, 0.4, 0.2, 0.05)}
# élasticité de l'emploi d'un groupe à son coût salarial RELATIF (substitution entre qualifications, à production
# donnée) [L : Kramarz et Philippon 2001 ; évaluations des allègements généraux, de −0,3 à −1,2] ; l'effet du coût
# salarial MOYEN passe déjà par l'équation d'emploi agrégée (pas de double compte).
ELAST_EMPLOI_COUT_RELATIF = {"basse": 0.3, "centrale": 0.6, "haute": 1.0}
# RSA : baisse des EFFECTIFS (H08) plutôt que du montant [D : DREES, environ 1,85 million de foyers, 12 Md€ de RSA
# versés] ; part des sorties qui sont des reprises d'emploi [H] ; revenu des sortants : cas types OpenFisca (m28).
RSA_FOYERS, RSA_MASSE_M = 1.85e6, 12_000.0
RSA_PART_EMPLOI = {"basse": 1 / 6, "centrale": 1 / 3, "haute": 1 / 2}
PRIME_ACTIVITE_SORTANT = 2_916.0  # €/an : prime d'activité d'une personne seule au SMIC à temps plein (243 €/mois, cas type m28, 2026)


def B13_erosion_patrimoine(annees, niveau):
    import m13_comportements as B13
    return B13.part_perdue_isf(annees, niveau=niveau)
HORIZON_DEFAUT = 2032    # fin du mandat
VARIABLES = {"ecart_production": "Écart de production (% du PIB potentiel, v0.7)", "pib_potentiel": "PIB potentiel (v0.7)",
             "emploi_structurel": "Emploi structurel (milliers, v0.7)", "pib": "PIB en volume (M€ 2015)", "c": "Consommation des ménages", "fbcf": "Investissement", "x": "Exportations",
             "m": "Importations", "emploi": "Emploi (milliers)", "chomage": "Taux de chômage (%)", "pc": "Prix à la consommation (indice)",
             "salaire": "Salaire moyen par tête", "rdb": "Revenu disponible brut (M€)", "solde_pib": "Solde public (% du PIB)",
             "dette_pib": "Dette publique (% du PIB)", "recettes": "Recettes publiques (M€)", "depenses": "Dépenses publiques (M€)",
             "tuc_industrie": "Taux d'utilisation des capacités, industrie (%)",
             "croissance": "Croissance du PIB en volume (%)", "inflation": "Inflation (prix à la consommation, %)",
             "recettes_pib": "Recettes publiques (% du PIB)", "depenses_pib": "Dépenses publiques (% du PIB)",
             "interets_pib": "Charge d'intérêts de la dette (% du PIB)", "taux_apparent": "Taux apparent de la dette (%)",
             "pensions_pib": "Pensions de droit direct (% du PIB)", "retraites_pour_100_actifs": "Retraités pour 100 actifs",
             "part_industrie": "Industrie manufacturière (% du PIB, valeur ajoutée)", "emploi_industrie": "Emploi industriel (milliers)",
             "population_active": "Population active (milliers)", "rnb": "Revenu national brut, en valeur (M€)",
             "taux_epargne": "Taux d'épargne des ménages (% du RDB)", "solde_exterieur_pib": "Solde extérieur courant (% du PIB)"}
EN_POINTS = {"ecart_production", "chomage", "solde_pib", "dette_pib", "tuc_industrie", "croissance", "inflation", "recettes_pib", "depenses_pib",
             "interets_pib", "taux_apparent", "pensions_pib", "retraites_pour_100_actifs", "part_industrie", "taux_epargne",
             "solde_exterieur_pib"}


def derivees(mod, r, ex, pensions_M, retraites_k):
    """Indicateurs dérivés d'une trajectoire simulée (DataFrame M8) : taux de croissance, ratios au PIB, retraites."""
    r = r.copy()
    m = mod.macro
    pib1 = pd.concat([pd.Series({mod.B: float(m.pib[mod.B])}), r.pib])
    pc1 = pd.concat([pd.Series({mod.B: float(m.p_c[mod.B])}), r.pc])
    r["croissance"] = (pib1 / pib1.shift(1) - 1).reindex(r.index) * 100
    r["inflation"] = (pc1 / pc1.shift(1) - 1).reindex(r.index) * 100
    for k in ("recettes", "depenses", "interets"):
        r[k + "_pib"] = r[k] / r.pib_nominal * 100
    r["pensions_pib"] = pd.Series(pensions_M).reindex(r.index) / r.pib_nominal * 100
    r["population_active"] = ex.population_active.reindex(r.index)
    if "solde_exterieur" in r.columns:
        r["solde_exterieur_pib"] = r.solde_exterieur / r.pib_nominal * 100
    r["retraites_pour_100_actifs"] = pd.Series(retraites_k).reindex(r.index) / r.population_active * 100
    return r


def modele(base: int) -> M8.Modele:
    if base not in _MODELES:
        _MODELES[base] = M8.Modele(base)
    return _MODELES[base]


def _serie_g(mod, ex, points, debut, montee=1):
    """Consommation publique modifiée de `points` de PIB à partir de `debut`, atteints linéairement en `montee` ans."""
    # V7-04 (audit V7) : rapportée à la consommation des APU facturée par M8 (p3, hors ISBLSM) et non à P3 S13+S15 du
    # TES, qui sous-évaluait le coût de 8,3 %
    g_part = float(mod.apu.loc[mod.B].p3)
    frac = lambda t: min(1.0, (t - debut + 1) / max(1, montee)) if t >= debut else 0.0  # noqa: E731
    return ex.conso_publique * pd.Series({t: 1 + frac(t) * points / 100 * mod.macro.pib_cp[mod.B] / g_part
                                          for t in ex.conso_publique.index})


def regle_age(p: dict) -> str:
    """Règle M9 : {"age": 60, "debut": 2028, "mode": "progressif"|"immediat"} ou ancienne forme {"regle": ...}.
    Options (finalisation 2026-11) : "duree" (trimestres requis, ou "2014" pour le calendrier de la loi de 2014),
    "duree_mode" ("immediat" | "progressif", un trimestre par génération), "groupe" (âge de départ d'un groupe de
    carrières longues, ou "ref" : conditions actuelles maintenues) et "groupe_part" (fraction de chaque génération)."""
    if "age" in p:
        d = int(p.get("debut", DEBUT_DEFAUT))
        r = f"{float(p['age']):g}@{d}:{p.get('mode', 'progressif')}"
        if p.get("duree") is not None:
            r += "|D=2014" if str(p["duree"]) == "2014" else f"|D={float(p['duree']):g}@{d}:{p.get('duree_mode', 'immediat')}"
        if p.get("groupe") is not None:
            r += f"|G={p['groupe']}:{float(p.get('groupe_part', 0.0)):g}"
        return r
    return str(p["regle"])


def debut_socio_fiscal(mesures) -> int:
    """Année d'entrée en vigueur commune des mesures de ménages (M10) et des transferts ; la première si plusieurs."""
    d = [int(m.get("parametres", {}).get("debut", DEBUT_DEFAUT)) for m in mesures
         if m["type"] in ("bareme_ir", "rsa", "prime_activite", "allocations_familiales", "transferts_menages", "csg", "pfu", "isf",
                          "aides_logement")]
    return min(d) if d else DEBUT_DEFAUT


def construire(scenario: dict, mod, central=None, journal=None):
    """Exogènes de référence et du scénario, et informations complémentaires (distribution, M9)."""
    H = scenario.get("hypotheses", {})
    NIV_COMP = H.get("comportements", AUDIT.get("niveau_m13", "centrale"))   # réactions des hauts revenus (M13) : basse, centrale, haute
    NIV7 = H.get("comportements_v07", "centrale")    # v0.7 : intensité des comportements de la phase 3 (basse, centrale, haute)
    NIV7_LEV = NIV7 if NIV7 in ("basse", "centrale", "haute") else "centrale"   # niveau des paramètres propres aux mesures
    # v0.8 : niveaux par famille de paramètres (analyse de sensibilité un à un) : offre_travail, incidence, ac, rd, formation
    NIVM = {g: H.get("niveaux_mesures", {}).get(g, NIV7_LEV) for g in ("offre_travail", "incidence", "ac", "rd", "formation")}
    SURCH = H.get("surcharges") or {}
    ans = range(mod.B + 1, scenario.get("horizon", HORIZON_DEFAUT) + 1)
    rho = H.get("fermeture_offre", M8.RHO_DEFAUT)
    mesures = scenario.get("mesures", [])
    info = {"distribution": None, "statique": {}}
    kw = {"fermeture_offre": rho}
    ages = [m for m in mesures if m["type"] == "age_legal"]
    import m8_reference as RF
    R = RF.compte_reference(mod, range(mod.B + 1, max(2035, max(ans)) + 1), journal=(journal.append if journal is not None else (lambda *a: None)))
    nom_ref = scenario.get("hypotheses", {}).get("reference", "inchangee")
    ref = RF.exogenes_variante(mod, range(mod.B + 1, max(2035, max(ans)) + 1), nom_ref,
                               journal=(journal.append if journal is not None else (lambda *a: None)))
    info["reference"] = RF.VARIANTES_REFERENCE[nom_ref]
    ref.fermeture_offre = rho
    if NIV7 != "centrale":
        ref.comportements = dict(NIVEAUX_COMPORT[NIV7])
    if SURCH:
        ref.comportements = {**(ref.comportements or {}), **{k: v for k, v in SURCH.items() if k not in ("KAPPA_PRIX", "MU_IMPORT")}}
        if "KAPPA_PRIX" in SURCH:
            ref.kappa_prix = SURCH["KAPPA_PRIX"]
        if "MU_IMPORT" in SURCH:
            ref.mu_import = SURCH["MU_IMPORT"]
    if H.get("fermeture_mode"):
        ref.fermeture_mode = H["fermeture_mode"]
    if central is None and (NIV7 != "centrale" or H.get("fermeture_mode") or SURCH or rho != M8.RHO_DEFAUT):
        # v0.7 : la référence est recalculée avec les mêmes comportements que le scénario (sinon l'écart mêlerait
        # l'effet de la mesure et celui du changement de paramètres) ; potentiel de référence mis à jour
        an_r = range(mod.B + 1, max(2035, max(ans)) + 1)
        central = mod.simuler(an_r, ref)
        if ref.lpot_ref is not None:
            ref.lpot_ref = np.log(central["pib_potentiel"]).copy()
            central = mod.simuler(an_r, ref)
    var = copy.deepcopy(ref)
    if central is None:
        central = R["trajectoire"] if nom_ref == "inchangee" else mod.simuler(range(mod.B + 1, max(2035, max(ans)) + 1), ref)
    info["pensions_reference"] = R["pensions"]
    if ages:
        import m9_retraites as R9
        act = R9.ActiviteSeniors()
        pens = R9.Pensions(act)
        k = act.estimer_part_emploi()
        regle = regle_age(ages[-1]["parametres"])
        l9 = R9.liens_m8(mod, ans, regle, "actuelle", act, pens, k, central=central)
        base9 = R9.liens_m8(mod, ans, "actuelle", "actuelle", act, pens, k)
        fact = (l9["population_active"] / base9["population_active"]).reindex(var.population_active.index).fillna(1.0)
        if M8.SPEC.get("marche_travail") == "ws":
            # refonte v2 (M30) : les actifs seniors supplémentaires entrent par la composante « retraites » de la population
            # active. Une part k (0,89, estimée sur le relèvement de 2010 : Δ emploi / Δ activité des 60-64 ans, 2010-2019)
            # reste dans son emploi : c'est un maintien dans l'emploi existant, non une offre de travail à absorber par les
            # salaires ; elle est comptée en emploi (emploi_additionnel). La part (1 − k) rejoint le chômage et est absorbée
            # par le marché du travail (pas de chômage structurel de composition permanent : hypothèse abandonnée, voir V2-02).
            import m30_population_active as M30
            import m31_marche_travail as M31
            # V2-04 : paramètres différenciés (relèvement / abaissement), transmission et substitutions hors ARE
            phi = M31.RETRAITE["transmission"]
            d_act = l9["emploi_additionnel"] / k                      # Δ actifs seniors (milliers)
            M30.poser(var, "retraites", var.population_active * (fact - 1) * phi)
            var.emploi_additionnel = M31.emploi_retraite(d_act * phi)
            l9 = dict(l9, emploi_additionnel=var.emploi_additionnel,
                      ajust_prestations=l9["ajust_prestations"] * phi * (1 - M31.RETRAITE["substitution_hors_are"]))
        else:
            var.population_active = var.population_active * fact
            var.emploi_additionnel = l9["emploi_additionnel"]
        var.ajust_prestations = var.ajust_prestations.add(l9["ajust_prestations"], fill_value=0.0)
        info["statique"]["pensions_M€"] = {int(t): float(v) for t, v in l9["ajust_prestations"].items()}
        info["regle_age"] = regle
        info["seniors"] = {"actifs": (var.population_active - ref.population_active), "emploi": l9["emploi_additionnel"],
                           "pensions_M": l9["ajust_prestations"]}
        info["retraites_variante"] = {t: P9 * pens.masse(t, regle)[0] / pens.masse(t, "actuelle")[0]
                                      for t, (_, P9) in R["pensions"].items()}
    mm = {"impots": 0.0, "prestations": 0.0, "annee": 2024, "debut": debut_socio_fiscal(mesures)}
    m_, apu = mod.macro, mod.apu
    A0 = FIN_REF                                           # année de référence des montants (euros de 2025)
    pib0 = float(m_.pib_cp[A0])
    idx_nom = (central.pib_nominal / pib0).to_dict()       # indexation des montants sur le PIB nominal de référence
    ab = apu.loc[mod.B]
    ratio0 = float((ab.te - ab.p3 - ab.d62pay - ab.d41pay) / m_.pib_cp[mod.B])
    niveaux = {}
    extras, comport = [], {}
    analytique = {"impots": 0.0, "prestations": 0.0}
    def ajouter_niveau(k, debut, v):
        niveaux.setdefault(k, pd.Series({a: 0.0 for a in var.population_active.index}))
        for a in niveaux[k].index:
            if a >= debut:
                niveaux[k][a] += v
    def ajouter_niveau_progressif(k, debut, v, premiere=PROFIL_REPERCUSSION):
        niveaux.setdefault(k, pd.Series({a: 0.0 for a in var.population_active.index}))
        for a in niveaux[k].index:
            if a >= debut:
                niveaux[k][a] += v * (premiere if a == debut else 1.0)
    def repercussion_tva(taux, points):
        return REPERCUSSION_TVA_V07[(taux, "hausse" if points > 0 else "baisse")]
    def ajouter_transfert(debut, montant_M):                # M€ de 2025, indexés sur le PIB nominal
        aj = var.ajust_prestations.copy()
        for a in idx_nom:
            if a >= debut:
                aj[a] = aj.get(a, 0.0) + montant_M * idx_nom[a]
        var.ajust_prestations = aj
    def ajouter_recette_apu(debut, montant_M):              # recette publique hors revenu des ménages (points de PIB)
        cal = var.calage
        for a in idx_nom:
            if a >= debut:
                cal["recettes"][a] = cal["recettes"].get(a, 0.0) + montant_M / pib0 * 100
    choc_w = {}
    for m in mesures:
        t, p = m["type"], m.get("parametres", {})
        debut = int(p.get("debut", DEBUT_DEFAUT))
        if t == "depense_publique":
            var.conso_publique = _serie_g(mod, var, float(p["points_pib"]), debut)
        elif t in ("depense_fonction", "emploi_public"):
            md = float(p["md"]) if t == "depense_fonction" else float(p["milliers"]) * COUT_AGENT_PUBLIC / 1e3
            var.conso_publique = _serie_g(mod, var, md * 1e3 / pib0 * 100, debut, int(p.get("montee", 1)))
        elif t == "investissement_public":
            md = float(p["md"])
            # v1.2 : montée en charge optionnelle (AUDIT["montee_invest_public"], défaut 1 an = v1.1) et élasticité du capital
            # public modifiable (AUDIT["elast_capital_public"]) pour distinguer infrastructures et investissements de transition
            n_ip = int(AUDIT.get("montee_invest_public", 1))
            rp = {a: (min(1.0, (a - debut + 1) / n_ip) if a >= debut else 0.0) for a in var.autres_investissements.index}
            f0 = md * 1e3 / float(m_.p_fbcf[A0]) / float(var.autres_investissements[A0])
            var.autres_investissements = pd.Series({a: v * (1 + f0 * rp[a]) for a, v in var.autres_investissements.items()})
            # effet d'offre du capital public : élasticité de la production au capital public 0,08 (Bom et Ligthart
            # 2014, méta-analyse ; 0,12 pour les infrastructures), capital public net ≈ 55 % du PIB, dépréciation 4 %/an,
            # capital productif l'année suivant l'investissement ; transmis comme gain de productivité par tête
            kg, niv_prev, prod = 0.0, 0.0, {}
            for a in sorted(idx_nom):
                e_cp = AUDIT.get("elast_capital_public") if AUDIT.get("elast_capital_public") is not None else H.get("elasticite_capital_public", ELAST_CAPITAL_PUBLIC)
                niv_a = e_cp / PART_CAPITAL_PUBLIC * kg / (pib0 / 1e3) if a > debut else 0.0
                prod[a] = niv_a - niv_prev
                niv_prev = niv_a
                kg = kg * (1 - DEPRECIATION_PUBLIQUE) + md * rp.get(a, 0.0)
            base_p = var.productivite if var.productivite is not None else pd.Series(dtype=float)
            var.productivite = pd.Series({a: float(base_p.get(a, 0.0)) + prod.get(a, 0.0) for a in var.population_active.index})
            info["statique"]["capital_public_productivite_%"] = {int(a): float(sum(v for b2, v in prod.items() if b2 <= a) * 100) for a in prod}
            base_r = var.autres_depenses_pib
            var.autres_depenses_pib = pd.Series({a: float(base_r.get(a, ratio0)) + md * 1e3 / pib0 * rp.get(a, 0.0)
                                                 for a in var.population_active.index})
            # lot 1 : investissement public additionnel en points de PIB de base, lu par la règle d'or D (FBCF des APU)
            sup0 = getattr(var, "fbcf_apu_pib_supplement", None)
            var.fbcf_apu_pib_supplement = pd.Series({a: (float(sup0.get(a, 0.0)) if sup0 is not None else 0.0)
                                                     + 100 * md * 1e3 / pib0 * rp.get(a, 0.0) for a in var.population_active.index})
        elif t == "recherche":
            # v0.7 : aide publique à la R&D des entreprises (Md€ de 2025 par an) : dépense publique (subvention), R&D privée
            # additionnelle comptée en investissement, productivité par le stock de R&D (délai DELAI_RD)
            md = float(p["md"])
            base_r = var.autres_depenses_pib
            var.autres_depenses_pib = pd.Series({a: float(base_r.get(a, ratio0)) + (md * 1e3 / pib0 if a >= debut else 0.0)
                                                 for a in var.population_active.index})
            rd = md * ADDITIONNALITE_RD[NIVM["rd"]]
            f = 1 + rd * 1e3 / float(m_.p_fbcf[A0]) / float(var.autres_investissements[A0])
            var.autres_investissements = pd.Series({a: v * (f if a >= debut else 1.0) for a, v in var.autres_investissements.items()})
            stock, niv_prev, prod = 0.0, 0.0, {}
            for a in sorted(idx_nom):
                niv_a = ELAST_STOCK_RD[NIVM["rd"]] * stock / (STOCK_RD_2025 / 1e3) if a >= debut + DELAI_RD else 0.0
                prod[a] = niv_a - niv_prev
                niv_prev = niv_a
                stock = stock * (1 - DEPREC_RD) + (rd if a >= debut else 0.0)
            base_p = var.productivite if var.productivite is not None else pd.Series(dtype=float)
            var.productivite = pd.Series({a: float(base_p.get(a, 0.0)) + prod.get(a, 0.0) for a in var.population_active.index})
            comport["recherche"] = {"rd_privee_additionnelle_Md€": rd, "productivite_2047_%": 100 * sum(prod.values())}
        elif t == "formation":
            # v0.7 : formation professionnelle (Md€ de 2025 par an) : consommation publique et baisse du chômage structurel
            # progressive (5 ans) — exploratoire
            md = float(p["md"])
            var.conso_publique = _serie_g(mod, var, md * 1e3 / pib0 * 100, debut)
            eff = EFFET_FORMATION[NIVM["formation"]] * md
            var.chomage_structurel = pd.Series({a: u - (eff * min(1.0, (a - debut + 1) / 5) if a >= debut else 0.0)
                                                for a, u in var.chomage_structurel.items()})
            comport["formation_chomage_structurel_pt"] = -eff
        elif t == "point_indice":
            ajouter_niveau("salaire_public", debut, float(p["hausse"]))
        elif t == "taux_is":
            var.taux_is = pd.Series({a: (M8.S.taux_is().get(a, 25.83) if a < debut else float(p["taux"])) for a in range(2019, max(ans) + 1)})
            # supplément de profits après impôt (statique, année de la microsimulation), distribué en partie (M14)
            tau0 = float(ref.taux_is.get(debut, ref.taux_is.iloc[-1]))
            is0 = 0.15 * float(apu.d5rec[mod.B]) * mod.macro.pib_cp[mm["annee"]] / mod.macro.pib_cp[mod.B]
            mm["profits"] = mm.get("profits", 0.0) + is0 * (tau0 - float(p["taux"])) / tau0
            d_is = is0 * (float(p["taux"]) - tau0) / tau0                   # supplément d'IS (M€), signe : hausse > 0
            lam = INCIDENCE_SALAIRES["is"][NIVM["incidence"]]
            ajouter_niveau("ancre_salaire", debut, float(np.log1p(-lam * d_is / float(mod.men.d1[A0]))))
            comport["incidence_is_salaires"] = lam
        elif t == "transferts_menages":
            mm["prestations"] += float(p["points_pib"]) / 100 * mod.macro.pib_cp[mm["annee"]]
        elif t == "transfert_md":                        # v1.2 : transfert aux ménages en Md€ de 2025, daté (scénarios C)
            ajouter_transfert(debut, float(p["md"]) * 1e3)
        elif t == "energie_import":
            for prod in ("CPA_B", "CPA_C19", "CPA_D"):
                var.prix_import[prod] = [x * (1 + float(p["hausse"]) if a >= debut else 1.0) for a, x in zip(var.prix_import.index, var.prix_import[prod])]
        elif t == "salaires":
            choc_w[debut] = choc_w.get(debut, 0.0) + float(np.log1p(float(p["hausse"])))
        elif t == "smic" and M8.SPEC.get("marche_travail") == "ws":
            # refonte v2 (M31) : la part permanente de la hausse déplace la cible de la courbe de salaire (Σ) et donc le
            # chômage structurel endogène de M8 ; la diffusion est transitoire ; l'effet de composition (coût relatif
            # des groupes bas) s'ajoute au chômage structurel de base
            import m31_marche_travail as M31
            dsm = M31.smic(float(p["hausse"]), AUDIT.get("niveau_smic", "centrale"), AUDIT.get("elasticite_smic"))
            choc_w[debut] = choc_w.get(debut, 0.0) + float(np.log1p(dsm["masse"]))
            ajouter_niveau("smic_ws", debut, float(np.log1p(dsm["permanente"])))
            du = dsm["composition_pt"]
            var.chomage_structurel = pd.Series({a: u + (du * min(1.0, (a - debut + 1) / M31.MONTEE_COMPOSITION) if a >= debut else 0.0)
                                                for a, u in var.chomage_structurel.items()})
            ajouter_recette_apu(debut, -float(p["hausse"]) * 100 * COUT_PUBLIC_POINT_SMIC)
            comport["smic_v2"] = {**{k: v for k, v in dsm.items() if k != "diffusion"},
                                  "cout_public_M€": float(p["hausse"]) * 100 * COUT_PUBLIC_POINT_SMIC}
        elif t == "smic" and AUDIT.get("smic_v12"):
            # v1.2 : marché du travail segmenté en cinq groupes de salaire. (1) Hausse de la masse salariale = somme des
            # diffusions pondérées par la masse ; la part liée aux salariés au SMIC est permanente (ancre), la diffusion
            # au-delà se résorbe selon l'équation de salaire. (2) Emploi : perte d'emplois peu qualifiés due à la hausse
            # du coût RELATIF des groupes bas (substitution, à production donnée) → chômage structurel, montée sur 3 ans.
            # (3) Absorption dans les marges / prix : par les équations de prix et de partage de la valeur ajoutée.
            h = float(p["hausse"])                                            # fraction (0,15 pour +15 %)
            dif = SMIC_DIFFUSION[AUDIT.get("niveau_smic", "centrale")]
            grp = list(SMIC_GROUPES.values())
            dm = sum(g[1] * d * h for g, d in zip(grp, dif))                  # hausse de la masse salariale
            perm = grp[0][1] * h                                              # part permanente (salariés au SMIC)
            choc_w[debut] = choc_w.get(debut, 0.0) + float(np.log1p(dm))
            ajouter_niveau("ancre_salaire", debut, float(np.log1p(perm)))
            eps = AUDIT.get("elasticite_smic") or ELAST_EMPLOI_COUT_RELATIF[AUDIT.get("niveau_smic", "centrale")]
            demp = -eps * sum(g[0] * (d * h - dm) for g, d in zip(grp, dif))   # variation relative de l'emploi salarié
            du = -demp * 100 * 0.88                                            # points de chômage (salariés ≈ 88 % de l'emploi)
            var.chomage_structurel = pd.Series({a: u + (du * min(1.0, (a - debut + 1) / 3) if a >= debut else 0.0)
                                                for a, u in var.chomage_structurel.items()})
            ajouter_recette_apu(debut, -float(p["hausse"]) * 100 * COUT_PUBLIC_POINT_SMIC)
            comport["smic_v12"] = {"hausse_masse_salariale_%": 100 * dm, "part_permanente_%": 100 * perm,
                                   "elasticite_cout_relatif": eps, "chomage_structurel_pt": du,
                                   "diffusion": dict(zip(SMIC_GROUPES, dif)),
                                   "cout_public_M€": float(p["hausse"]) * 100 * COUT_PUBLIC_POINT_SMIC}
        elif t == "smic":
            choc_w[debut] = choc_w.get(debut, 0.0) + float(np.log1p(PART_SMIC_DIFFUSION * float(p["hausse"])))
            # coût public direct : allègements généraux indexés sur le SMIC et bas salaires publics
            ajouter_recette_apu(debut, -float(p["hausse"]) * 100 * COUT_PUBLIC_POINT_SMIC)
            comport["smic_cout_public_M€"] = float(p["hausse"]) * 100 * COUT_PUBLIC_POINT_SMIC
        elif t == "cotisations_employeurs":
            md = float(p["md"])
            d1, d61 = float(mod.men.d1[A0]), float(mod.men.d61[A0])
            d1_choc = (d1 - float(mod.apu.d1pay[A0])) if M8.SPEC.get("marche_travail") == "ws" else d1   # v2 : coût marchand
            choc_w[debut] = choc_w.get(debut, 0.0) + float(np.log1p(md * 1e3 / d1_choc))
            if M8.SPEC.get("marche_travail") == "ws":
                # refonte v2 : la mesure modifie le coin socio-fiscal ; l'incidence de long terme n'est plus imposée (λ)
                # mais résulte de la courbe de salaire (M8 : cible du coût salarial et chômage structurel endogène)
                # coin rapporté aux rémunérations versées hors APU (la courbe de salaire porte sur le secteur marchand ;
                # une baisse de cotisations des employeurs publics est un transfert interne aux APU)
                import m31_marche_travail as M31
                d1_m = d1 - float(mod.apu.d1pay[A0])
                dcoin = M31.coin_cotisations_employeurs(md * 1e3, d1_m)
                ajouter_niveau("coin_socio_fiscal", debut, dcoin)
                comport["coin_socio_fiscal_cotisations"] = dcoin
            else:
                # v0.8 : seule une part λ de la baisse (ou hausse) revient aux salariés à long terme ; le coût du travail
                # reste durablement modifié de (1 − λ)
                lam = INCIDENCE_SALAIRES["cotisations"][NIVM["incidence"]]
                ajouter_niveau("ancre_salaire", debut, float(np.log1p((1 - lam) * md * 1e3 / d1)))
                comport["incidence_cotisations_salaires"] = lam
            base_tc = var.taux_cotisations if var.taux_cotisations is not None else pd.Series(dtype=float)
            var.taux_cotisations = pd.Series({a: float(base_tc.get(a, 1.0)) * ((1 + md * 1e3 / d61) if a >= debut else 1.0)
                                              for a in var.population_active.index})
        elif t == "tva":
            rec = float(p["points"]) * RENDEMENT_POINT_TVA
            ajouter_niveau("impots_produits", debut, rec / float(apu.d2rec[A0]))
            rp = repercussion_tva("normal", float(p["points"]))
            ajouter_niveau_progressif("prix_conso", debut, float(np.log1p(rp * PART_TAUX_NORMAL * float(p["points"]) / 120)))
            mm["profits"] = mm.get("profits", 0.0) - (1 - rp) * rec        # part non répercutée : marges des entreprises
            extras.append(("tva_normale", -rec * rp))
            comport["tva_repercussion"] = rp
            comport["tva_M€"] = rec
        elif t == "tva_reduite":
            rec = float(p["points"]) * RENDEMENT_POINT_TVA_REDUITE
            ajouter_niveau("impots_produits", debut, rec / float(apu.d2rec[A0]))
            rp = repercussion_tva("reduit", float(p["points"]))
            ajouter_niveau_progressif("prix_conso", debut, float(np.log1p(rp * PART_TAUX_REDUITS * float(p["points"]) / 108)))
            mm["profits"] = mm.get("profits", 0.0) - (1 - rp) * rec
            extras.append(("tva_reduite", -rec * rp))
            comport["tva_reduite_repercussion"] = rp
        elif t == "temps_travail":
            # V7-T06 (audit V7) : couverture partielle (temps partiel, forfaits jours, non-salariés, salariés déjà au-delà
            # de 37 h) [H 0,5 ; 0,35-0,65]
            dh = (float(p["heures"]) / 35.0 - 1.0) * (COUVERTURE_DUREE_TRAVAIL if float(p["heures"]) > 35 else 1.0)
            n = int(p.get("montee", 2))
            perte = (1 - COMPENSATION_PRODUCTIVITE_HORAIRE) * dh          # productivité par tête (log approx.)
            if dh > 0 and AUDIT["heures_remunerees"]:
                # v1.1 (audit A-07) : hausse de la durée sous forme d'heures supplémentaires RÉMUNÉRÉES (programme
                # Horizons : « ≈ 1 000 € par an pour un salarié au SMIC »). En v1.0, la productivité par tête augmentait
                # (+ e_h × dh) sans hausse du salaire par tête : baisse artificielle du coût salarial unitaire et des prix.
                # Correction minimale : les heures productives sont rémunérées à la productivité horaire (coût salarial
                # unitaire inchangé à l'impact) ; exonération des cotisations sur la rémunération supplémentaire.
                e_h = ELAST_PRODUCTION_HEURES[AUDIT["niveau_heures"]]
                perte = e_h * dh
                # V7-T06 : heures supplémentaires payées en totalité (annonce du candidat : ≈ 1 000 € par an au SMIC)
                hausse_w = dh
                for k_ in range(n):                                   # même profil que la productivité (n ans)
                    choc_w[debut + k_] = choc_w.get(debut + k_, 0.0) + float(np.log1p(hausse_w)) / n
                ajouter_recette_apu(debut, -hausse_w * float(mod.men.d61[A0]))
                comport["temps_travail_v11"] = {"elasticite_production_heures": e_h, "salaire_par_tete_%": 100 * hausse_w,
                                                "couverture": COUVERTURE_DUREE_TRAVAIL,
                                                "exoneration_cotisations_M€": hausse_w * float(mod.men.d61[A0])}
            base_p = var.productivite if var.productivite is not None else pd.Series(dtype=float)
            var.productivite = pd.Series({a: float(base_p.get(a, 0.0)) + (perte / n if debut <= a < debut + n else 0.0)
                                          for a in var.population_active.index})
            # fonction publique : embauches compensatrices (coût en points de PIB) — pour une BAISSE de la durée seulement ;
            # V7-T07 : pour une hausse, la réduction des effectifs publics n'est pas dans le programme (H03 la porte)
            if dh < 0:
                cout = -perte * float(apu.d1pay[A0]) / pib0 * 100
                var.conso_publique = _serie_g(mod, var, cout, debut)
            comport["temps_travail_productivite_%"] = perte * 100
        elif t == "droits_douane":
            tau = float(p["taux"])
            f = 1 + tau * PART_HORS_UE * REPERCUSSION_DOUANE
            for prod in var.prix_import.columns:
                var.prix_import[prod] = [x * (f if a >= debut else 1.0) for a, x in zip(var.prix_import.index, var.prix_import[prod])]
            ajouter_recette_apu(debut, tau * PART_HORS_UE * float(m_.m_cp[A0]) * RECETTE_NETTE_DOUANE)
            if p.get("riposte", True):
                g = 1 - ELAST_EXPORT_DOUANE * tau * PART_EXPORT_HORS_UE
                var.demande_mondiale = pd.Series({a: v * (g if a >= debut else 1.0) for a, v in var.demande_mondiale.items()})
        elif t == "logements_sociaux":
            md = float(p["milliers"]) * COUT_LOGEMENT_SOCIAL / 1e3
            # V7-06 (audit V7) : même traitement que l'investissement hors APU (A-01) : additionnalité nette et montée en
            # charge ; part foncière hors FBCF [H 15 %]
            a_, n_ = HORS_APU["additionnalite"][AUDIT.get("niveau_hors_apu", "centrale")], HORS_APU["montee"][AUDIT.get("niveau_hors_apu", "centrale")]
            prof = {a: (min(1.0, (a - debut + 1) / n_) if a >= debut else 0.0) for a in var.autres_investissements.index}
            base_ai = float(var.autres_investissements[A0])
            var.autres_investissements = pd.Series({a: v * (1 + a_ * (1 - PART_FONCIER_LOGEMENT) * md * prof[a] * 1e3 / float(m_.p_fbcf[A0]) / base_ai)
                                                    for a, v in var.autres_investissements.items()})
            base_r = var.autres_depenses_pib
            var.autres_depenses_pib = pd.Series({a: float(base_r.get(a, ratio0)) + (SUBVENTION_LOGEMENT * md * 1e3 / pib0 if a >= debut else 0.0)
                                                 for a in var.population_active.index})
        elif t == "investissement_hors_apu":
            # phase 6 (corpus) : investissement financé hors administrations publiques (établissement public de crédit,
            # entreprises publiques marchandes) ; effet de demande seul, sans coût pour le solde ni la dette maastrichtienne
            # des APU ; part subventionnée optionnelle (part_publique) comptée en dépense publique.
            md = float(p["md"])
            if AUDIT["hors_apu_v11"]:
                # v1.1 (audit A-01) : en v1.0, 100 % additionnel, plein régime dès la première année, sans effet d'offre ni
                # risque de requalification (borne haute documentée comme telle). Désormais : additionnalité nette a
                # (part qui n'aurait pas été réalisée sans le pôle public, nette de l'éviction des autres crédits
                # financés par la même épargne réglementée), montée en charge sur n ans, effet d'offre optionnel
                # (élasticité du capital public appliquée à la part additionnelle), part requalifiée en dépense des APU.
                niv = AUDIT["niveau_hors_apu"]
                a_, n_ = HORS_APU["additionnalite"][niv], HORS_APU["montee"][niv]
                if AUDIT.get("hors_apu_additionnalite") is not None:
                    a_ = float(AUDIT["hors_apu_additionnalite"])
                e_k, rq = HORS_APU["elasticite_offre"][niv], AUDIT.get("requalification", 0.0)
                mob = float(AUDIT.get("hors_apu_mobilisation", 1.0))      # part des 100 Md€ effectivement collectée et prêtée
                prof = {a: (min(1.0, (a - debut + 1) / n_) if a >= debut else 0.0) for a in var.autres_investissements.index}
                base_ai = float(var.autres_investissements[A0])
                var.autres_investissements = pd.Series({a: v * (1 + a_ * mob * md * prof[a] * 1e3 / float(m_.p_fbcf[A0]) / base_ai)
                                                        for a, v in var.autres_investissements.items()})
                if e_k:
                    kg, niv_prev, prod = 0.0, 0.0, {}
                    for a in sorted(idx_nom):
                        niv_a = e_k / PART_CAPITAL_PUBLIC * kg / (pib0 / 1e3) if a > debut else 0.0
                        prod[a] = niv_a - niv_prev
                        niv_prev = niv_a
                        kg = kg * (1 - DEPRECIATION_PUBLIQUE) + a_ * mob * md * prof.get(a, 0.0)
                    base_p = var.productivite if var.productivite is not None else pd.Series(dtype=float)
                    var.productivite = pd.Series({a: float(base_p.get(a, 0.0)) + prod.get(a, 0.0) for a in var.population_active.index})
                # encours des prêts du pôle (Md€ de 2025) : prêts bruts mob × md × montée, amortis linéairement sur T ans [H]
                T_ = int(AUDIT.get("hors_apu_maturite", 20))
                prets = {a: mob * md * prof.get(a, 0.0) for a in sorted(idx_nom)}
                encours = {t: sum(l * max(0.0, 1 - (t - s_) / T_) for s_, l in prets.items() if s_ <= t) for t in prets}
                cout = float(AUDIT.get("hors_apu_cout_encours", 0.0))
                if rq or cout:
                    # v1.1b (audit B) : la requalification ne porte que sur l'investissement ADDITIONNEL réalisé par des
                    # emprunteurs classés dans les APU (la part non additionnelle est déjà dans la référence : la compter
                    # était un double compte de la v1.1) ; coût des bonifications et pertes à la charge de l'État :
                    # cout × encours par an, en dépense publique.
                    base_r = var.autres_depenses_pib
                    var.autres_depenses_pib = pd.Series({a: float(base_r.get(a, ratio0))
                                                         + (rq * a_ * mob * md * prof.get(a, 0.0) + cout * encours.get(a, 0.0)) * 1e3 / pib0
                                                         for a in var.population_active.index})
                info["hors_apu_encours_Md€_2025"] = {int(t): float(v) for t, v in encours.items()}
                info["hors_apu_additionnel_Md€_2025"] = {int(t): float(a_ * mob * md * prof.get(t, 0.0)) for t in prets}
                comport["hors_apu_v11"] = {"additionnalite": a_, "montee_ans": n_, "elasticite_offre": e_k, "requalification": rq, "mobilisation": mob, "cout_encours": cout}
                continue
            f = 1 + md * 1e3 / float(m_.p_fbcf[A0]) / float(var.autres_investissements[A0])
            var.autres_investissements = pd.Series({a: v * (f if a >= debut else 1.0) for a, v in var.autres_investissements.items()})
            pp = float(p.get("part_publique", 0.0))
            if pp:
                base_r = var.autres_depenses_pib
                var.autres_depenses_pib = pd.Series({a: float(base_r.get(a, ratio0)) + (pp * md * 1e3 / pib0 if a >= debut else 0.0)
                                                     for a in var.population_active.index})
        elif t == "impots_production":
            md = float(p["md"])
            ajouter_recette_apu(debut, md * 1e3)
            lam = INCIDENCE_SALAIRES["impots_production"][NIVM["incidence"]]
            mm["profits"] = mm.get("profits", 0.0) - md * 1e3 * (1 - REPERCUSSION_IMPOTS_PRODUCTION - lam)
            ajouter_niveau("ancre_salaire", debut, float(np.log1p(-lam * md * 1e3 / float(mod.men.d1[A0]))))
            comport["incidence_impots_production_salaires"] = lam
            va_m = float(m_.pib_cp[A0]) * 0.8
            # V7-05 (audit V7) : la répercussion sur les prix est permanente (supplément de marge cible de toutes les
            # branches marchandes, en niveau, au lieu d'un calage de la seule année de début résorbé par la correction
            # d'erreur) ; la part conservée en profits paie l'IS (taux effectif [H] 25 %)
            dmk = float(np.log1p(REPERCUSSION_IMPOTS_PRODUCTION * md * 1e3 / va_m))
            mb = dict(var.marges_branche or {})
            for b_ in mod.BR:
                cur = dict(mb.get(b_, {}))
                for a in var.population_active.index:
                    if a >= debut:
                        cur[a] = cur.get(a, 0.0) + dmk
                mb[b_] = cur
            var.marges_branche = mb
            ajouter_recette_apu(debut, -md * 1e3 * (1 - REPERCUSSION_IMPOTS_PRODUCTION - lam) * TAUX_IS_EFFECTIF_PROFITS)
        elif t == "recettes_neutres":
            ajouter_recette_apu(debut, float(p["md"]) * 1e3)
        elif t == "recette_ciblee":
            # v1.1 (audit A-02) : recette annoncée dont l'assiette réagit (érosion : optimisation, évasion, baisse des
            # volumes), avec montée en charge et incidence explicite. « entreprises » : le prélèvement réduit les profits
            # (compte des sociétés M21 : autofinancement, dividendes) ; « patrimoine », « finance » : très hauts
            # patrimoines, propension à consommer quasi nulle (pas d'effet de demande, hypothèse inchangée) ;
            # « fraude » : rendement non certain, montée en charge ; « ue » : moindre transfert à l'étranger (neutre).
            md, ass = float(p["md"]), p["assiette"]
            if not AUDIT.get("recettes_v11", True):           # traduction de la version 1.0 (recette neutre)
                ajouter_recette_apu(debut, md * 1e3)
                continue
            niv = AUDIT["niveau_recettes"]
            n_ = int(p.get("montee", RECETTES_CIBLEES[ass]["montee"]))
            cal = var.calage
            nets = {}
            for a in idx_nom:
                if a < debut:
                    continue
                k = a - debut
                er = (B13_erosion_patrimoine(k, niv) if ass == "patrimoine" else RECETTES_CIBLEES[ass]["erosion"][niv])
                nets[a] = md * 1e3 * (1 - er) * min(1.0, (k + 1) / n_)
                cal["recettes"][a] = cal["recettes"].get(a, 0.0) + nets[a] / pib0 * 100
            if ass == "entreprises":
                mm["profits"] = mm.get("profits", 0.0) - md * 1e3 * (1 - RECETTES_CIBLEES[ass]["erosion"][niv])
            comport.setdefault("recettes_ciblees", []).append({"assiette": ass, "annonce_M€": md * 1e3,
                                                               "net_M€": {int(a): v for a, v in nets.items()}})
        elif t == "taxe_carbone":
            rec = float(p["euros_tonne"]) * RENDEMENT_EURO_TONNE
            ajouter_niveau("impots_produits", debut, rec / float(apu.d2rec[A0]))
            ajouter_niveau("prix_conso", debut, float(np.log1p(rec / float(m_.c_cp[A0]))))
            extras.append(("energie", -rec))
            comport["taxe_carbone_M€"] = rec
        elif t == "pfu":
            import m13_comportements as B13
            st = float(p["points"]) * RENDEMENT_POINT_PFU
            fr = B13.fourchette(B13.part_perdue_pfu, float(p["points"]))
            net = st * (1 - fr[NIV_COMP])
            analytique["impots"] += net
            extras.append(("haut_decile", -net))
            comport["pfu"] = {"statique_M€": st, **{f"net_{k}_M€": st * (1 - v) for k, v in fr.items()}}
        elif t == "isf":
            import m13_comportements as B13
            st = float(p["taux_moyen"]) / 100 * ASSIETTE_ISF - RENDEMENT_IFI
            fr = {k: sum(B13.part_perdue_isf(a, niveau=k) for a in range(5)) / 5 for k in ("basse", "centrale", "haute")}
            net = st * (1 - fr[NIV_COMP])
            analytique["impots"] += net
            extras.append(("top1", -net))
            comport["isf"] = {"statique_M€": st, **{f"net_{k}_M€": st * (1 - v) for k, v in fr.items()}}
        elif t == "successions":
            import m13_comportements as B13
            st = float(p["variation"]) * RENDEMENT_SUCCESSIONS
            fr = B13.fourchette(B13.part_perdue_successions)
            if AUDIT.get("erosion_successions") is not None:        # v1.2 : variantes 25 / 40 / 50 %
                fr = {**fr, NIV_COMP: float(AUDIT["erosion_successions"])}
            # V7-11 : montée en charge sur deux ans (anticipation des donations avant la réforme)
            ajouter_recette_apu(debut, 0.5 * st * (1 - fr[NIV_COMP]))
            ajouter_recette_apu(debut + 1, 0.5 * st * (1 - fr[NIV_COMP]))
            comport["successions"] = {"statique_M€": st, **{f"net_{k}_M€": st * (1 - v) for k, v in fr.items()}}
        elif t == "rsa_effectifs":
            # v1.2 (H08) : baisse du NOMBRE d'allocataires. Une part j des sortants reprend un emploi (moitié chômeurs
            # inscrits → baisse du chômage structurel ; moitié inactifs → hausse de la population active) et perçoit la
            # prime d'activité ; les autres sortent sans emploi (perte sèche du RSA). Montée en charge sur 3 ans.
            j = RSA_PART_EMPLOI[AUDIT.get("niveau_rsa", "centrale")]
            n_sortants = float(p["baisse"]) / 100 * RSA_FOYERS
            n_emploi = j * n_sortants
            economie = n_sortants * RSA_MASSE_M / RSA_FOYERS - n_emploi * PRIME_ACTIVITE_SORTANT / 1e6
            for k_ in range(3):
                ajouter_transfert(debut + k_, -economie / 3)
            pa0 = float(var.population_active[A0]) if A0 in var.population_active.index else float(var.population_active.iloc[0])
            # V7-T01 : composante « participation » de M30 (une modification directe serait effacée par M30.ajouter)
            import m30_population_active as M30
            M30.ajouter(var, "participation", {a: (0.5 * n_emploi / 1e3 * min(1.0, (a - debut + 1) / 3) if a >= debut else 0.0)
                                               for a in var.population_active.index})
            du = -0.5 * n_emploi / 1e3 / pa0 * 100
            var.chomage_structurel = pd.Series({a: u + (du * min(1.0, (a - debut + 1) / 3) if a >= debut else 0.0)
                                                for a, u in var.chomage_structurel.items()})
            comport["rsa_effectifs"] = {"sortants": n_sortants, "reprises_emploi": n_emploi, "economie_nette_M€": economie,
                                        "chomage_structurel_pt": du}
        elif t == "assurance_chomage":
            v = float(p["variation"])
            ajouter_transfert(debut, v * DEPENSE_ASSURANCE_CHOMAGE)
            var.chomage_structurel = pd.Series({a: u + (EFFET_AC[NIVM["ac"]] * v * 10 if a >= debut else 0.0)
                                                for a, u in var.chomage_structurel.items()})
        elif t == "minimum_vieillesse":
            mt = float(p["hausse"]) * DEPENSE_ASPA
            ajouter_transfert(debut, mt)
            extras.append(("bas_retraites", mt))
        elif t == "indexation_pensions":
            import m9_retraites as R9
            pens9 = R9.Pensions(R9.ActiviteSeniors())
            prix, sal = R9.trajectoires_m8(pens9, central, mod.macro.p_c[mod.B], mod.B)
            n = int(p.get("duree", 5))
            rev = {a: (float(p["points"]) if debut <= a < debut + n else 0.0) for a in range(1940, max(ans) + 1)}
            dp = {}
            for a in ans:
                if a >= debut:
                    dp[a] = (pens9.masse(a, "actuelle", salaires=sal, prix=prix, revalo=rev)[1]
                             - pens9.masse(a, "actuelle", salaires=sal, prix=prix)[1]) / 1e6
            var.ajust_prestations = var.ajust_prestations.add(pd.Series(dp), fill_value=0.0)
            info["statique"]["pensions_M€"] = {**info["statique"].get("pensions_M€", {}), **{int(a): float(v) for a, v in dp.items()}}
            extras.append(("pensions", float(p["points"]) / 100))
        elif t == "reindustrialisation":
            prods = p.get("produits", CAT.INDUSTRIE_DEFAUT)
            var.reindustrialisation = {"produits": {x: 1 - float(p["baisse_parts_importees"]) for x in prods}, "debut": debut,
                                       "duree": int(p.get("duree", 5)), "surcout": float(p.get("surcout", 0.10))}
            var.phi_impose = central.phi
    # --- v0.7 : offre de travail (M15) — participation et heures des ménages selon les incitations financières
    lev15 = {}
    for m in mesures:
        t, p = m["type"], m.get("parametres", {})
        if t in ("rsa", "prime_activite", "allocations_familiales", "aides_logement"):
            lev15[t] = lev15.get(t, 0.0) + float(p["facteur"]) - 1
        elif t == "bareme_ir" and (p.get("taux") or {}).get("1", (p.get("taux") or {}).get(1)) is not None:
            lev15["ir_t1"] = 100 * (float((p.get("taux") or {}).get("1", (p.get("taux") or {}).get(1))) - 0.11)
        elif t == "csg":
            lev15["csg_activite"] = float(p.get("activite_points", 0.0))
            if M8.SPEC.get("marche_travail") == "ws" and float(p.get("activite_points", 0.0)):
                import m31_marche_travail as M31      # refonte v2 : la CSG sur l'activité entre dans le coin socio-fiscal
                ajouter_niveau("coin_socio_fiscal", int(p.get("debut", DEBUT_DEFAUT)), M31.coin_csg_activite(float(p["activite_points"])))
    if lev15 and H.get("offre_travail", True):
        import m15_offre_travail as M15
        e15 = M15.effets(lev15, NIVM["offre_travail"])
        d0 = debut_socio_fiscal(mesures)
        dpa, dh = e15["population_active_milliers"], e15["heures_pct_emploi"] / 100
        if M8.SPEC.get("marche_travail") == "ws":
            import m30_population_active as M30           # refonte v2 : composante « participation » (point d'entrée unique)
            M30.ajouter(var, "participation", {a: (dpa * min(1.0, (a - d0 + 1) / 2) if a >= d0 else 0.0) for a in var.population_active.index})
        else:
            var.population_active = pd.Series({a: v + (dpa * min(1.0, (a - d0 + 1) / 2) if a >= d0 else 0.0) for a, v in var.population_active.items()})
        base_p = var.productivite if var.productivite is not None else pd.Series(dtype=float)
        var.productivite = pd.Series({a: float(base_p.get(a, 0.0)) + (dh / 2 if d0 <= a < d0 + 2 else 0.0) for a in var.population_active.index})
        comport["offre_travail"] = {"population_active_milliers": dpa, "heures_pct_emploi": 100 * dh,
                                    "detail": {k: v for k, v in e15["detail"].items() if abs(v["participation_milliers"]) > 0.5}}
    if choc_w:
        var.choc_salaire = pd.Series(choc_w)
    if niveaux:
        var.niveaux = {**(var.niveaux or {}), **niveaux}
    # --- mesures des ménages : microsimulation (OpenFisca) et mesures analytiques sur les mêmes microdonnées
    reforme, calc = CAT.reforme_openfisca(mesures)
    csg = [m for m in mesures if m["type"] == "csg"]
    logt = [m for m in mesures if m["type"] == "aides_logement"]
    if reforme or csg or logt or extras:
        import m10_couplage as C
        if journal is not None:
            journal.append("microsimulation des ménages (OpenFisca) : quelques minutes")
        base = C.evaluer("base", None)
        if reforme:
            nom = "scn_" + hashlib.sha1(json.dumps(reforme, sort_keys=True).encode()).hexdigest()[:10]
            r = C.evaluer(nom, reforme, calculer=calc)
        else:
            r = base
        d_ir = (r["ir_net"] - base["ir_net"]) / 1e6
        # réactions des hauts revenus (M13) aux taux des tranches supérieures
        import m13_comportements as B13
        perte = 0.0
        for m in mesures:
            if m["type"] == "bareme_ir":
                for tr, v in (m["parametres"].get("taux") or {}).items():
                    tr = int(tr)
                    if tr >= 3:
                        anc = {3: 0.41, 4: 0.45}[tr]
                        fr = B13.fourchette(B13.part_perdue_ir, tr, float(v))
                        perte += d_ir * fr[NIV_COMP]
                        comport[f"ir_tranche_{tr}"] = {"statique_M€": d_ir, **{f"net_{k}_M€": d_ir * (1 - x) for k, x in fr.items()},
                                                      "departs_foyers": B13.fourchette(B13.departs_hauts_revenus, tr, float(v), anc)}
            if m["type"] == "bareme_ir_complet" and hasattr(C, "_prep"):   # en reprise : montant net déjà enregistré
                # v1.2 : réaction des hauts revenus (élasticité du revenu imposable e, M13 : 0,1 / 0,2 / 0,35) sur le
                # gain statique venant des foyers dont le revenu par part dépasse le seuil de la 4e tranche actuelle :
                # part perdue = e · τ1 / (1 − τ0), τ0 = 45 %, τ1 = taux supérieur du nouveau barème.
                fo = C._prep()
                dn = (r["net_foyer"] - base["net_foyer"]) * fo.poids.reindex(r["net_foyer"].index).fillna(0)
                parts = (fo.nbptr if "nbptr" in fo.columns else pd.Series(1.0, index=fo.index)).reindex(dn.index).fillna(1.0)
                haut = (fo.rfr.reindex(dn.index).fillna(0) / parts) > 82_341
                d_haut = d_ir * float(dn[haut].sum()) / float(dn.sum()) if abs(float(dn.sum())) > 0 else 0.0
                t1 = float(m["parametres"]["bareme"][-1][1])
                e_ = {"basse": 0.1, "centrale": 0.2, "haute": 0.35}
                fr = {k: min(0.9, v * t1 / (1 - 0.45)) for k, v in e_.items()}
                perte += d_haut * fr[NIV_COMP]
                comport["bareme_ir_complet"] = {"statique_M€": d_ir, "statique_hauts_revenus_M€": d_haut,
                                                **{f"net_{k}_M€": d_ir - d_haut * x for k, x in fr.items()}}
        for m in csg:
            d, tot = C.csg_foyers(float(m["parametres"].get("activite_points", 0)), float(m["parametres"].get("retraite_points", 0)))
            r = C.reforme_analytique(r, d, tot)
            comport["csg_M€"] = tot
        x = C.mesure_pour_m8(base, r)
        mm["impots"] += x["impots"] - perte + analytique["impots"]
        mm["prestations"] += x["prestations"]
        fonctions = []
        for m in logt:
            f = float(m["parametres"]["facteur"])
            mm["prestations"] += C.total_prestation(base, "aide_logement", f)
            fonctions.append(C.extra_prestation("aide_logement", f))
        for prof, montant in extras:
            if prof == "pensions":
                taux = montant
                def fp(k, men, ind, foyers, taux=taux):
                    fo = C._prep()
                    pf = fo.pensions.reindex(foyers.index).fillna(0).groupby(foyers).sum()
                    return taux * pf.reindex(men.index).fillna(0) * 1.06
                fonctions.append(fp)
            else:
                fonctions.append(C.extra_profil(montant, prof))
        extra = (lambda k, men, ind, foyers: sum(f(k, men, ind, foyers) for f in fonctions)) if fonctions else None
        D = C.distribution(base, r, extra=extra)
        info["distribution"] = D.reset_index().to_dict(orient="records")
        info["inegalites"] = D.attrs.get("inegalites")
        info["groupes"] = D.attrs.get("groupes")
        info["menages"] = D.attrs.get("menages")
        import m14_heterogeneite as H14
        mm["conso"] = H14.ajustement_conso(info["distribution"], H.get("pmc", "central"))
        info["statique"]["ajustement_conso_M€"] = mm["conso"]
        info["statique"].update({"impot_revenu_M€": x["impots"] - perte + analytique["impots"], "prestations_versees_M€": mm["prestations"],
                                 "droits_M€": {v: (r[v] - base[v]) / 1e6 for v in C.PRESTATIONS}})
    if info.get("menages") is None and H.get("distribution_dynamique", True):
        import m10_couplage as C
        base = C.evaluer("base", None)
        info["menages"] = C.distribution(base, base).attrs.get("menages")
    # v0.8 : informations pour la distribution dynamique (M16)
    cot = pd.Series(0.0, index=var.population_active.index)
    d0 = min([int(me_.get("parametres", {}).get("debut", DEBUT_DEFAUT)) for me_ in mesures] or [DEBUT_DEFAUT])
    for me_ in mesures:
        if me_["type"] == "cotisations_employeurs":
            d1_ = float(mod.men.d1[A0])
            deb_ = int(me_["parametres"].get("debut", DEBUT_DEFAUT))
            cot = cot + pd.Series({a: (float(np.log1p(float(me_["parametres"]["md"]) * 1e3 / d1_)) if a >= deb_ else 0.0) for a in cot.index})
    tr16 = []
    for me_ in mesures:
        p_, deb_ = me_.get("parametres", {}), int(me_.get("parametres", {}).get("debut", DEBUT_DEFAUT))
        if me_["type"] == "assurance_chomage":
            tr16.append((float(p_["variation"]) * DEPENSE_ASSURANCE_CHOMAGE, "chomeurs", deb_))
        elif me_["type"] == "transferts_menages":
            tr16.append((float(p_["points_pib"]) / 100 * float(central["pib_nominal"][2025]), "prestations", deb_))
        elif me_["type"] == "point_indice":
            tr16.append((float(p_["hausse"]) * MASSE_POINT_INDICE, "salaires", deb_))
    info["m16"] = {"transferts": tr16, "cot_employeurs": cot, "successions_M": float((comport.get("successions") or {}).get(f"net_{NIV_COMP}_M€", 0.0)),
                   "debut": d0, "prix_fiscal": (var.niveaux or {}).get("prix_conso")}
    energ = [p_ for p_ in ("CPA_B", "CPA_C19", "CPA_D") if p_ in var.prix_import.columns]
    if energ:
        info["m16"]["energie"] = np.log(var.prix_import[energ].mean(axis=1) / ref.prix_import[energ].mean(axis=1))
    info["comportements"] = comport
    mm["variante_pmc"] = H.get("pmc", "central")
    mm["variante_distribution"] = H.get("distribution_profits", "central")
    if mm["impots"] or mm["prestations"] or mm.get("profits") or mm.get("conso"):
        var.mesure_menages = mm
    return ref, var, ans, info


VERSION_MODELE = "2.0-dev"   # refonte v2 ; configuration p4 = v1.2 à l identique, p5 = marché du travail endogène


def empreintes() -> dict:
    """Version du modèle et empreintes du code et des données (reproductibilité, version 0.4) : SHA-256 tronqué de
    chaque module de src/ et simulateur/, et du registre des téléchargements (chaque fichier de données y figure
    avec son URL, sa date et son SHA-256)."""
    import hashlib
    import pathlib as _p
    rac = _p.Path(__file__).resolve().parents[1]
    code = {f"{d}/{f.name}": hashlib.sha256(f.read_bytes()).hexdigest()[:12]
            for d in ("src", "simulateur") for f in sorted((rac / d).glob("*.py"))}
    reg = rac / "data" / "raw" / "_registre.json"
    tout = hashlib.sha256("".join(code.values()).encode()).hexdigest()[:12]
    return {"version": VERSION_MODELE, "code": tout, "modules": code,
            "donnees": hashlib.sha256(reg.read_bytes()).hexdigest()[:12] if reg.exists() else None}


def depuis_curseurs(scenario: dict) -> dict:
    """Traduit un scénario de l'interface ({"curseurs": [{"cle", "valeur"}]}) en mesures du catalogue."""
    if "curseurs" not in scenario:
        return scenario
    cur = {c["cle"]: c for c in CAT.CURSEURS}
    sc = dict(scenario)
    sc["mesures"] = list(scenario.get("mesures", [])) + [cur[x["cle"]]["mesure"](float(x["valeur"])) for x in scenario["curseurs"]]
    return sc


def executer(scenario: dict) -> dict:
    scenario = depuis_curseurs(scenario)
    t0 = time.time()
    journal = []
    mod = modele(scenario.get("base", 2022))
    H = scenario.get("hypotheses", {})
    ref, var, ans, info = construire(scenario, mod, journal=journal)
    if H.get("europe", True):
        import m11_europe as EU
        c, v, E = EU.simuler_couple(mod, ans, ref, var, theta=H.get("prime_risque", EU.THETA_PRIME))
        europe = E.reset_index().rename(columns={"index": "annee"}).to_dict(orient="records")
    else:
        c, v = mod.simuler(ans, ref), mod.simuler(ans, var)
        europe = None
    P = info["pensions_reference"]
    pm_ref = {t: P[t][0] for t in P}
    nb_ref = {t: P[t][1] for t in P}
    dpm = info["statique"].get("pensions_M€", {})
    pm_var = {t: pm_ref[t] + dpm.get(t, 0.0) for t in pm_ref}
    nb_var = info.get("retraites_variante", nb_ref)
    c, v = derivees(mod, c, ref, pm_ref, nb_ref), derivees(mod, v, var, pm_var, nb_var)
    traj = {}
    for k in VARIABLES:
        traj[k] = {"reference": {int(t): float(c[k][t]) for t in ans}, "scenario": {int(t): float(v[k][t]) for t in ans},
                   "ecart": {int(t): float(v[k][t] - c[k][t] if k in EN_POINTS else (v[k][t] / c[k][t] - 1) * 100) for t in ans},
                   "unite_ecart": "points" if k in EN_POINTS else "%"}
    dyn = None
    if info.get("menages") is not None and H.get("distribution_dynamique", True):
        import m16_distribution_dynamique as M16
        import m10_couplage as C
        i16 = info["m16"]
        dyn = M16.calculer(info["menages"], c, v, prix_fiscal=i16.get("prix_fiscal"), cot_employeurs=i16["cot_employeurs"],
                           energie=i16.get("energie"), successions_M=i16["successions_M"], debut=i16["debut"],
                           energie_decile=C._profil("energie"), horizons=[t for t in M16.HORIZONS if t in ans or t == min(ans)],
                           seniors=info.get("seniors"), transferts=i16.get("transferts"))
    incert = None
    n = int(H.get("incertitude", 0))
    if n:
        import m12_incertitude as MC
        sc = copy.deepcopy(scenario)

        def f_var(mod_, ans_, rho):
            sc["hypotheses"]["fermeture_offre"] = rho
            return construire(sc, mod_)[1]

        def f_ref(mod_, ans_, rho):
            sc["hypotheses"]["fermeture_offre"] = rho
            return construire(sc, mod_)[0]
        df = MC.monte_carlo(mod, ans, {"scenario": (f_var, f_ref)}, n=n, horizons=tuple(sorted({a for a in (DEBUT_DEFAUT, DEBUT_DEFAUT + 2, ans[-1]) if a in ans})))
        tir = df[df.tirage > 0]
        incert = {int(a): {col: [float(g[col].quantile(0.05)), float(g[col].quantile(0.95))] for col in ("pib", "emploi", "prix", "solde", "dette")}
                  for a, g in tir.groupby("annee")}
    profils_res = None
    reforme, _ = CAT.reforme_openfisca(scenario.get("mesures", []))
    ANALYTIQUES = ("csg", "tva", "tva_reduite", "taxe_carbone", "indexation_pensions", "aides_logement")
    mes_ = scenario.get("mesures", [])
    if H.get("profils", True) and (reforme or any(m["type"] in ANALYTIQUES for m in mes_)):
        from simulateur import profils
        profils_res = profils.comparer(reforme)
        aj = profils.ajustements_analytiques(mes_, profils_res)
        for pr_ in profils_res:
            pr_["variation_revenu_disponible"] += aj[pr_["profil"]]
    return {"scenario": scenario, "trajectoires": traj, "distribution": info["distribution"], "statique": info["statique"],
            "inegalites": info.get("inegalites"), "groupes": info.get("groupes"), "distribution_dynamique": dyn,
            "comportements": info.get("comportements"), "version": empreintes(), "reference": info.get("reference"),
            "profils": profils_res,
            "europe": europe, "incertitude": incert, "transparence": transparence(scenario), "duree_s": round(time.time() - t0),
            "journal": journal}


def transparence(scenario: dict) -> dict:
    """Fiche de transparence exigée par le cahier des charges (§ 17.1)."""
    mes = []
    modules = {"M8", "M1"}
    for m in scenario.get("mesures", []):
        c = CAT.MESURES[m["type"]]
        modules.update(c["modules"])
        mes.append({"type": m["type"], "libelle": c["libelle"], "parametres": m.get("parametres", {}), "niveau_de_preuve": c["preuve"], "limites": c["limites"]})
    H = scenario.get("hypotheses", {})
    if H.get("europe", True):
        modules.add("M11")
    return {
        "mesures": mes,
        "hypotheses": {
            "compte_de_reference": "Trajectoire à politique inchangée (aucune mesure nouvelle après la loi de finances 2026), qui n'est pas une prévision : "
                                   "recalée sur les comptes observés 2023-2025 ; croissance, chômage et inflation du FMI (octobre 2026) jusqu'en 2031, puis "
                                   "productivité +0,7 %/an et chômage 7 % (hypothèses du COR) ; population active et pensions selon la démographie de l'Insee "
                                   "et la législation actuelle (M9) ; OAT à 10 ans au dernier niveau observé ; dépenses publiques et prestations hors "
                                   "pensions à leur rythme 2011-2019 ; finances publiques calculées par le modèle.",
            "fermeture_offre": H.get("fermeture_offre", M8.RHO_DEFAUT),
            "europe": H.get("europe", True),
            "productivite": "productivité apparente issue du calage (FMI jusqu'en 2031), puis 0,7 %/an (COR)"},
        "donnees": "Insee, Eurostat, DGFiP, DREES, FMI, OpenFisca-France 177 ; registre complet avec empreintes : resultats/registre_telechargements.json",
        "modeles": sorted(modules),
        "parametres_sensibles": ["fermeture d'offre ρ (0,1-0,25)", "élasticité de l'emploi au coût du travail (calibrée, 0,2-0,6)",
                                 "effet du chômage sur les salaires (calibré)", "élasticité de l'investissement au coût du capital (fragile)",
                                 "prime de risque sur la dette (3 pb par point)", "délai de transmission des prix d'importation"],
        "incertitudes": "Intervalle à 90 % si demandé (tirages des paramètres estimés et calibrés) ; n'inclut ni l'incertitude sur les données, "
                        "ni celle sur la spécification des équations, ni celle sur l'environnement international.",
        "limites": ["Effets statiques des mesures socio-fiscales (pas de réaction de l'offre de travail ni du recours).",
                    "Modèle annuel, volumes non chaînés : horizon recommandé inférieur à 10 ans.",
                    "Pas de flux physiques d'énergie ni de matières.",
                    "Les taux d'intérêt n'agissent que sur l'investissement et la charge de la dette.",
                    "Aucune note globale n'est attribuée : les résultats sont des écarts conditionnels à un compte de référence."],
    }


def main():
    sc = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    res = executer(sc)
    out = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else RACINE / "outputs" / (pathlib.Path(sys.argv[1]).stem + "_resultats.json")
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    from simulateur import restitution
    restitution.ecrire_html(res, out.with_suffix(".html"))
    print(out, out.with_suffix(".html"), res["duree_s"], "s")


if __name__ == "__main__":
    main()
