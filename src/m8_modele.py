"""M8 — Modèle macro-sectoriel dynamique annuel (version 0.1) : bouclage du bloc productif (M5), des équations de
comportement (lot 7), du revenu des ménages et des administrations publiques.

Pas annuel. Année de base B : un tableau entrées-sorties observé (2010-2022). Volumes aux prix de l'année de base
(pas de chaînage : acceptable sur un horizon de 5 à 10 ans, à revoir pour le long terme).

Enchaînement d'une année t (résolu par itérations de point fixe, amorties) :
 1. Prix : prix de la valeur ajoutée des 25 branches marchandes (équation de marge sur le coût salarial unitaire) ;
    branches non marchandes et immobilier : prix de la valeur ajoutée indexé sur le salaire moyen ; prix de production
    des 64 produits par le modèle de prix entrées-sorties (coûts intérieurs, prix d'importation par produit) ; prix des
    emplois finals (consommation, investissement, exportations, consommation publique).
 2. Salaire moyen par tête (courbe WS : prix à la consommation, productivité, part des salaires, chômage).
 3. Demande finale en volume : consommation (revenu disponible réel), consommation publique (exogène),
    investissement des 25 branches (accélérateur + coût d'usage du capital, dont l'impôt sur les sociétés), autres
    investissements (logement, administrations : exogènes), exportations (demande mondiale, compétitivité-prix).
 4. Importations : équation agrégée ; la répartition par produit garde la structure du tableau de base, avec un facteur
    commun d'ajustement des parts importées ; option de réindustrialisation : parts importées réduites par produit.
 5. Production par produit (Leontief), valeur ajoutée par branche, emploi par branche (équation de demande de travail),
    chômage (population active exogène, issue de M1 en projection).
 6. Revenus des ménages (masse salariale, revenus d'indépendants et du patrimoine, prestations, cotisations, impôts) et
    comptes des administrations publiques (recettes à taux apparents constants sauf mesure, dépenses, intérêts, dette).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

import m5_productif as m5
import m7_equations as E
import m7_series as S
from telechargement import jsonstat_dict, telecharger

_SIGMA_V08 = E.SIGMA_TRAVAIL
RHO_DEFAUT = 0.2    # v0.8 (0,15 avant) : estimé avec θ (phase31/estimation_theta.py), plage 0,1-0,3 ; fermeture d'offre des projections (sensibilité : 0 et 1)
THETA_K_ANTICIPATION = 1.0  # chantier A : part de l'écart d'offre non réalisé intégrée à la production de la cible de capital
#                           (1 = la cible de long terme porte sur la production de long terme, le potentiel) [H] ; 0,5 en sensibilité
THETA_C_PERMANENT = 0.65    # chantier A : part des ménages qui révisent leur revenu permanent = 1 − part des ménages contraints
#                           (« main-à-la-bouche ») ; 0,25-0,35 dans les modèles estimés de la zone euro (Coenen et Straub 2005 ;
#                           Ratto, Roeger et in 't Veld 2009, QUEST III) et 0,2-0,35 de ménages contraints en Europe (Kaplan,
#                           Violante et Weidner 2014) [L] ; plage 0,5-0,8
TOL_OFFRE = 1e-12           # chantier A : en deçà, la composante d'offre exogène est nulle (bruit d'arrondi)
PART_K_ANTICIPATION = 1.0  # v0.8 : part du capital dans l'écart de potentiel anticipé (voir phase31/estimation_theta.py)
THETA_ANTICIPATION = 0.75 # v0.8 : estimé par la durée des écarts de production (phase31/estimation_theta.py), plage 0,5-1,0 ; v0.7 : 1,5 v0.7 : demande alignée sur les révisions du PIB potentiel (revenu permanent) ; 1,5 ferme l'écart des chocs d'offre en rampe (tests 1,0 / 1,5 / 2,0, phase3/test_fermeture.py) [H]
AMORTI_PRODUCTION = 0.0  # v0.8 (0,3 en v0.7, choix fondé sur un défaut de code) ; v0.7 : terme proportionnel de la fermeture sur l'écart de production (vérifié par simulation)
AMORTI_FERMETURE = 0.0   # v0.8 : identique au terme proportionnel de la fermeture sur l'écart de production (0,3 avant) ; terme proportionnel du correcteur, limite les dépassements (calibré par simulation)
PROG_IR_ELAST = 1.8   # refonte v2 : élasticité de l'IR à sa base (ordre de grandeur des estimations OCDE pour la France) [L]
PROG_PART_IR = 0.35   # part de l'IR dans les impôts courants des ménages (2024 : ≈ 94 Md€ sur ≈ 270 Md€) [D, ordre de grandeur]
SIGMA_W = 1.0   # refonte v2 : élasticité de long terme du coût salarial cible au coin socio-fiscal (Mésange 2017 : 1, imposé) [L]
OKUN = 1.5      # points de PIB par point de chômage (ordre de grandeur des estimations françaises de la loi d'Okun)
# ---- Version 0.7 (phase 3) : bloc d'offre et fermeture par l'écart de production -------------------------------------
# Production potentielle : ln Y*_t = ln A_t + α ln K_{t−1} + (1 − α) ln N*_t + Σ_{s≤t} π_s, avec N* = population active ×
# (1 − u*), K le capital des branches marchandes, π les chocs de productivité par tête (mesures, chocs d'environnement)
# et A la productivité globale des facteurs de la référence, déduite de la trajectoire de référence en posant que son écart
# de production est −OKUN × (u − u*) (loi d'Okun ; aucune donnée d'écart de production n'est importée).
# ---- Version 0.9 (phase 3.4, branche phase34) : interrupteurs de spécification. Valeurs par défaut = v0.8 à l'identique.
# `configurer_v09()` active la nouvelle spécification ; chaque option peut être activée seule (effets isolés).
SPEC = {
    "demande_travail": "v08",     # "v08" : tendance = productivité apparente par tête (8 ans) ; "ces_heures" : tendance dérivée
                                  #   de la condition du premier ordre CES, en heures, nette de l'effet du coût réel horaire
    "cible_k": True,              # terme de capital dans la cible de long terme de l'emploi (v0.7) ; False en CES (la CPO
                                  #   du travail à production donnée ne fait pas intervenir le capital)
    "potentiel": "cobb_douglas",  # "ces_marchand" : CES normalisée sur la VA marchande + VA non marchande sans écart
    "sigma": None,                # élasticité de substitution capital-travail (None : E.SIGMA_TRAVAIL = 0,4, v0.8)
    "non_marchand": "v08",        # "branches" : emploi non marchand par sous-branche (O, P, Q, L), productivité par tête
                                  #   tendancielle propre à chaque sous-branche (8 ans avant l'origine)
    "salaire_public": "v08",      # "instrument" : salaire public par tête = prix à la consommation × dérive réelle
                                  #   tendancielle (8 ans) × décisions (`niveaux["salaire_public"]`), distinct du marchand
    "dette": "v08",               # "cohortes" : charge d'intérêts par cohortes d'émission (M17) au lieu du renouvellement 1/8
    "cout_travail": "v08",        # "net_subventions" : coût du travail = rémunérations (D1) − subventions sur les rémunérations
                                  #   (CICE, D391, 2013-2018), à l'estimation comme en simulation ; D1 et revenus inchangés
    # ---- phase 4.2 (branche phase42), chantier A : défauts = v0.9 à l'identique
    "prix_va": "v09",             # "ci_hausse" : prix de VA sensible aux hausses de coûts intermédiaires (M18, spécification V4) ;
                                  #   "frontiere" : cible de long terme = frontière des prix de facteurs (θ_b CSU + (1 − θ_b)
                                  #   coût du capital au prix de l'investissement), M18 / phase42/a2/b4
    "salaires": "v09",            # "brut" : équation v0.9 estimée sur les rémunérations brutes D1 ;
                                  #   "cible_conso" : cible de long terme en salaire réel de consommation (M19, W4) ;
                                  #   "cible_conso_smic" : W6, + SMIC endogène par sa règle légale
    "indexation_salaires": None,  # variante : indexation de court terme des salaires sur les prix imposée (sensibilité)
    "tension_prix": "v09",        # "aucune" : retire l'effet du TUC sur les prix de VA de l'industrie (la pente κ sur l'écart
                                  #   de production des autres branches est conservée) : non significatif (0,001 ± 0,001 par
                                  #   point), source de dérive dans les simulations longues (choc de taux, phase42/a2/b6)
    "capacites": "v09",           # "capital_desire" : capacité rapportée au capital désiré (coût d'usage), cf. _tuc
    "indexation_retard": 0.0,     # rattrapage : effet de l'inflation de l'année précédente sur le salaire ; 0,17 dérivé de
                                  #   l'équation trimestrielle 1997-2019 (phase42/a8_salaires_trimestriels.py), non ajusté
                                  #   sur les backtests (l'équation annuelle ne l'identifie pas)
    # ---- phase 4.3 (branche phase43), chantier B : défaut = v0.9 à l'identique
    # ---- refonte v2 (branche refonte-v2) : défaut = v1.2 à l'identique
    "marche_travail": "v12",      # "ws" : chômage structurel endogène (courbe de salaire WS, Mésange 2017) : les déplacements
                                  #   de la cible de long terme du salaire dus au coin socio-fiscal et au SMIC relatif
                                  #   (Exogenes.niveaux["coin_socio_fiscal"], ["smic_ws"]) déplacent u* de Σ/β, β = −γ/λ
                                  #   étant la semi-élasticité de long terme du salaire au chômage implicite de l'équation
                                  #   estimée ; u* endogène alimente l'emploi structurel (potentiel) et la fermeture
    "societes": "v09",            # "compte" : compte des sociétés non financières (M21) : intérêts (taux apparent, dette S11),
                                  #   IS sur le résultat courant, dividendes distribués (résultat de t − 1), épargne, capacité
                                  #   de financement, dette ; revenus du capital des ménages et du reste du monde reconstruits à
                                  #   partir des dividendes (les profits induits des mesures, M14, passent par ce compte)
    # ---- lot 2, chantier A (L2-02, déc. 2026) : absorption des chocs d'offre. Défauts = comportement antérieur à l'identique
    "choc_productivite": "brut",  # "efficience" : le choc `Exogenes.productivite` (π, productivité par tête) est un choc
                                  #   d'efficience du travail E (progrès technique au sens de Harrod), cohérent avec la
                                  #   demande de travail CES dont la tendance est déjà nette de l'effet du coût réel :
                                  #   cible d'emploi et terme de court terme × (1 − σ) (le coût réel, qui suit la
                                  #   productivité, porte le reste : à long terme Δln N = Δln q − π) ; potentiel : E × e^π
                                  #   dans la CES marchande (au lieu de + π sur le log du PIB total). "brut" : π retiré de
                                  #   l'emploi à production et coût réel donnés, + π sur le potentiel (v0.7) — à long terme
                                  #   la productivité par tête monte de π/(1 − σ) (fiche labo/fiches/A/RAPPORT.md)
    "investissement_cible": "effective",  # "anticipee" : la production de la cible de long terme de l'investissement des
                                  #   branches est la production effective + θ_K × écart d'offre non réalisé (voir
                                  #   Modele._ecart_offre) ; nul face à un choc de demande pur
    "fermeture_comptable": False, # lot 2 (10 déc. 2026, audit global) : "secteurs" = le supplément de demande de la fermeture
                                  #   EN ÉCART À LA RÉFÉRENCE (Zdev, 60 % consommation, 40 % investissement) est attribué aux
                                  #   secteurs : consommation des ménages (épargne, capacité de financement) et FBCF des
                                  #   branches marchandes (capital, compte des sociétés). False : demande servie à la
                                  #   production sans contrepartie dans les comptes d'agents (convention antérieure).
                                  #   "exterieur" : Zdev est une variation des exportations nettes (perte ou gain de
                                  #   compétitivité non modélisé par ailleurs, fuite de la demande vers l'extérieur dans
                                  #   l'union monétaire) : contrepartie dans le solde extérieur ; consommation et
                                  #   investissement gardent la seule part de référence.
    "conso_revenu": "courant",    # "permanent" : la cible de long terme de la consommation est le revenu réel courant
                                  #   + θ_C × écart d'offre non réalisé (révision du revenu permanent par les ménages non
                                  #   contraints) ; nul face à un choc de demande pur
    # ---- chantier Z1 (10 déc. 2026, L2-03) : diagnostic de la fermeture résiduelle Z. Défaut = comportement antérieur.
    "fermeture_variantes": "z",   # "z" : Zdev intégral (ρ Σ [(u − u*) − (u − u*)_réf], convention p5-p13) ; "aucune" :
                                  #   Zdev = 0 (Z gelé à la référence : les variantes ne se ferment que par les canaux
                                  #   explicites) ; "bornee" : l'état intégral Zdev est borné (anti-emballement) à
                                  #   ± fermeture_borne % du PIB en volume de l'année précédente [H, expérimental]
    "fermeture_borne": None,      # borne de |Zdev| en % du PIB (option "bornee" ; Z1 : 0,5 et 1) [H]
    # ---- consolidation C (10-11 déc. 2026) ----------------------------------------------------------------------------
    "fermeture_perimetre": "total",  # D2 : "marchand" = la fermeture des variantes ignore l'effet direct des emplois
                                     #   publics et des emplois directement financés sur le chômage
    "mecanismes": (),             # noms de mécanismes enregistrés dans MECANISMES (modules m40-m42) : chaque mécanisme
                                  #   remplace ou corrige une équation par un « crochet » (voir _crochet). () = cœur inchangé
    "interets_detenteurs": False, # C1 : la variation de la charge d'intérêts des APU (écart à sa part du PIB de l'année
                                  #   de base) est versée à ses détenteurs : non-résidents (revenus primaires du reste du
                                  #   monde), ménages (revenus de la propriété, via l'assurance-vie, avec un an de retard),
                                  #   reste aux sociétés financières (non modélisées) [A, parts ci-dessous]
    "phi_borne_haute": 3.0,       # C1 : borne haute de la recherche du facteur commun des parts importées (Z2-04)
}

# C1 : répartition de la détention de la dette publique (variations de la charge d'intérêts) [A] : non-résidents ≈ 50 %
# de la dette négociable de l'État (Banque de France, AFT, 2024-2025) ; ménages ≈ 17 % (assurance-vie en euros : les
# assureurs détiennent ≈ 20 % de la dette publique, taux de reversement ≈ 85 %) ; le reste (banques, assureurs,
# Eurosystème) reste dans les sociétés financières, hors champ des comptes d'agents du modèle.
REVENUS_SECONDAIRES_RDM = -0.0173   # D7 : B6G − B5G (S1), moyenne 2023-2025, part du PIB
ECART_REVENUS_PRIMAIRES = -0.0121   # D7 : B5G observé − revenus primaires simulés, moyenne 2023-2025
FIN_OBS_COMPTES = 2025              # D7 : dernière année observée (années calées exclues de l'attribution totale de Z)
def routage_prelevements(ex, t, pib_nominal):
    """D8 (13 déc. 2026) : prélèvements des mesures (M€ de l'année t) dont le payeur est le patrimoine des ménages.
    Ces recettes étaient ajoutées aux APU par le calage des recettes sans contrepartie dans le compte des ménages."""
    fr = getattr(ex, "flux_routage", None) if SPEC.get("routage_flux") else None
    if not fr:
        return 0.0
    return float(fr["prelevements_part_pib"].get(t, 0.0)) * pib_nominal


def routage_part(ex, cle, t):
    """D8 : part du PIB nominal d'un flux de routage (0 si l'option est inactive ou le flux absent)."""
    fr = getattr(ex, "flux_routage", None) if SPEC.get("routage_flux") else None
    return float((fr or {}).get(cle, {}).get(t, 0.0))


def routage_fbcf(ex, t, A):
    """D8 : investissement additionnel financé hors APU (pôle public bancaire), en M€ courants, porté par les sociétés
    emprunteuses (S11) : il entre dans leur FBCF et leur besoin de financement, donc leur dette."""
    fr = getattr(ex, "flux_routage", None) if SPEC.get("routage_flux") else None
    if not fr or not fr.get("fbcf_hors_apu_Md2025"):
        return 0.0
    v = float(fr["fbcf_hors_apu_Md2025"].get(t, 0.0))
    pi = A.get("pi_idx", {})
    # volume : l'incrément d'investissement suit la croissance de référence des « autres investissements » (audit A1)
    R = fr.get("ratio_ai", {})
    ai = ex.autres_investissements
    g = (float(ai[t]) / float(ai[2025]) / float(R.get(t, 1.0))) if (t in ai.index and 2025 in ai.index) else 1.0
    return v * 1e3 * g * ((pi[t] / pi[2025]) if (t in pi and 2025 in pi) else 1.0)


PEN_2025 = -0.296            # D8 : PEN fin 2025, % du PIB (Banque de France, rapport 2025 de la balance des paiements) [D]
PEN_G = 0.49                 # D8 : part de la dette publique détenue par les non-résidents (Eurostat, valeur de marché) [D]
PEN_RP = 0.0344              # D8 : taux apparent des passifs extérieurs privés, moyenne 2023-2025 (audit A2) [D]
PEN_SI = 0.55                # D8 : part des intérêts publics versée aux non-résidents, 2023-2025 (audit A2) [D]
ECART_SOLDE_EXT_BASE = 0.0029  # D7 : écart modèle − observé de la capacité de financement de la nation, 2023-2025 [A]
PART_INTERETS_RDM = 0.50
PART_INTERETS_MENAGES = 0.17

# Registre des mécanismes de la consolidation (remplis par les modules m40-m42 à leur import). Un mécanisme est un dict
# {nom_du_crochet: fonction(valeur_par_defaut, ctx) -> valeur}, ctx = variables locales au point d'appel (lecture seule,
# sauf les dictionnaires d'état A, H, niv, etat et l'objet modèle ctx["self"], où un mécanisme peut garder ses stocks).
MECANISMES = {}


def _crochet(nom, defaut, ctx):
    for m_ in SPEC["mecanismes"]:
        f = MECANISMES[m_].get(nom)
        if f is not None:
            defaut = f(defaut, ctx)
    return defaut


# refonte v2 : valeurs par défaut des interrupteurs ajoutés après la v1.2 (exclues de la clé du cache de la référence)
SPEC_DEFAUTS_V2 = {"marche_travail": "v12", "fermeture_comptable": False, "mecanismes": (), "fermeture_perimetre": "total",
                   "fermeture_part_publique": 0.0,
                   "comptes_exterieurs": False,
                   "routage_flux": False,
                   "point_indice_corrige": False,
                   "dividendes_s12": False,
                   "routage_flux_v2": False,        # audit A3 : UE, exonération des heures supplémentaires, impôts de production         # L2-D8c : dividendes non payés par S11 à la charge de S12   # L2-D8d : point d'indice limité au traitement indiciaire (0,57)
                   "fermeture_capital": True,       # D8 : la part FBCF de la fermeture crée du capital productif           # D8 : contreparties sectorielles des mesures (hors APU, prélèvements sur le patrimoine)
                   "fermeture_part_investissement": 0.4,   # D7 : part de la fermeture attribuée à la FBCF des sociétés     # D7 : "v2" = revenus secondaires et niveau des revenus primaires observés
                   "emploi_public_strict": False,   # D4 : φ et p portent sur l'emploi public seul (sans emploi_additionnel)
                   "postes_publics": False,
                   "paie_publique_brut": False,
                   "conso_effectif_reference": False,
                   "coin_facteur": 1.0,
                   "fermeture_vecteur_coherent": False,   # AUD-11 : vecteur de demande de Z selon fermeture_part_investissement (au lieu de 60/40 codé en dur)
                   "beta_ws_fixe": None,
                   "convergence_nu": 0.0,
                   "indexation_prestations_k": 1.0,
                   # mandat Z3 bis (14 déc. 2026) : règles d'indexation alternatives des dépenses publiques, en ÉCART à une
                   # trajectoire d'ancrage (ex._ancrage_fp, la référence centrale) : le central est inchangé par construction
                   "regle_autres_depenses": "pib_nominal",   # | "prix_pib" | "prix_conso" (pas de réaction au PIB réel)
                   "regle_achats_publics": "prix_conso",     # | "prix_pib"
                   "regle_salaire_public_theta": 0.0,        # part de l'écart de salaire réel privé (t−1) transmise
                   "regle_prestations_retard": 1,            # | 0 (prix de l'année)
                   "autres_depenses_parts": None,            # arbitrage Z3b : {indice: part} si regle_autres_depenses = "desagregee"       # mandat Z3 (test) : élasticité des prestations à l'écart de prix à la référence                 # mandat Z2 : dérive de la norme salariale (propriété NAIRU), défaut inactif                  # mandat Z : β (déplacement de u*) fixé indépendamment de γ si renseigné
                   "fermeture_sans_fiscalite": False,     # AUD-11 (variante) : consommation de fermeture hors assiette des impôts sur les produits   # émulateur v3 : facteur sur le coin socio-fiscal et le SMIC relatif des variantes   # L6-02 : terme dividendes de M14 appliqué aussi à la référence   # L6-01 : paie publique hors effet des cotisations des employeurs privés   # L2-G2 : postes publics annoncés en effectifs (VA non marchande, achats maintenus)
                   "participation_publique": 0.0,   # D4 (11 déc. 2026) : actifs supplémentaires par emploi public (p)
                   "travail_regle": None, "interets_detenteurs": False,
                   "phi_borne_haute": 3.0,
                   # chantier Z1 : options de la fermeture des variantes (sans effet sur la référence calibrée)
                   "fermeture_variantes": "z", "fermeture_borne": None,
                   # chantier A (L2-02) : sans effet sur la référence calibrée (nuls sans choc d'offre en écart à la
                   # référence du même régime) ; hors clé du cache de la référence, comme marche_travail
                   "choc_productivite": "brut", "investissement_cible": "effective", "conso_revenu": "courant"}
# chantier A (L2-02) : options de la configuration p9 (m23) = p8 + corrections de l'absorption des chocs d'offre
OPTIONS_A = {"choc_productivite": "efficience", "investissement_cible": "anticipee", "conso_revenu": "permanent"}


def taux_subvention_salaires():
    """Subventions sur les rémunérations (CICE) en part des rémunérations versées par les employeurs hors APU.
    Mesure : D39 reçues par l'ensemble des producteurs (S1) en écart à 2012, de 2013 à 2018 (Eurostat nasa_10_nf_tr) ;
    cohérente avec les créances publiées (11,3 Md€ en 2013, 17-18 en 2014-2016, ≈ 21-22 en 2017). Ventilation par branche
    inconnue : taux uniforme [D] (le CICE ciblait les salaires < 2,5 SMIC, donc surtout les branches à bas salaires)."""
    from telechargement import jsonstat_dict
    s_ = pd.Series(jsonstat_dict(json.loads((S.RACINE / "data" / "raw" / "eurostat_nasa_D39_D1_S11_S13_FR.json").read_text())))
    g = lambda it, sec, dr: pd.Series({int(k[-1]): v for k, v in s_.items() if dr in k and it in k and sec in k}).sort_index()  # noqa: E731
    d39 = g("D39", "S1", "RECV")
    d1m = g("D1", "S1", "PAID") - g("D1", "S13", "PAID")
    return pd.Series({t: (float(d39[t] - d39[2012]) / float(d1m[t]) if 2013 <= t <= 2018 else 0.0) for t in range(1995, 2031)})


def configurer_v09(**modifs):
    """Active la spécification v0.9 (ou une partie : passer les options à conserver en v0.8)."""
    SPEC.update({"demande_travail": "ces_heures", "cible_k": False, "potentiel": "ces_marchand", "sigma": 0.45,
                 "non_marchand": "branches", "salaire_public": "instrument", "dette": "cohortes", "cout_travail": "net_subventions"})
    SPEC.update(modifs)
    if SPEC["sigma"] is not None:
        E.SIGMA_TRAVAIL = SPEC["sigma"]


def configurer_v08():
    SPEC.update({"demande_travail": "v08", "cible_k": True, "potentiel": "cobb_douglas", "sigma": None,
                 "non_marchand": "v08", "salaire_public": "v08", "dette": "v08", "cout_travail": "v08",
                 "prix_va": "v09", "salaires": "v09", "indexation_salaires": None, "indexation_retard": 0.0, "capacites": "v09", "tension_prix": "v09",
                 "societes": "v09"})
    SPEC.update(SPEC_DEFAUTS_V2)          # refonte v2 : les interrupteurs v2 reviennent à leur défaut (v1.2)
    E.SIGMA_TRAVAIL = _SIGMA_V08


# Configuration candidate de la phase 4 (T1 + compte des sociétés), activable ; la v0.9 reste la configuration par défaut.
CANDIDATE_PHASE4 = {"prix_va": "frontiere", "tension_prix": "aucune", "societes": "compte"}


def configurer_phase4(**modifs):
    """v0.9 + candidate T1 (prix de VA sur la frontière des prix de facteurs, sans effet du TUC) + compte des sociétés."""
    configurer_v09(**{**CANDIDATE_PHASE4, **modifs})


DUREE_VIE_DETTE = 7.0  # v0.9 : durée de vie moyenne de la dette (années) servant aux poids d'émission (AFT : ≈ 7 ans en 2010,
#                         ≈ 8,5 ans depuis 2021 [à vérifier sur les bulletins]) [C]
ALPHA_K = 0.35          # part du capital dans la fonction de production (comptes nationaux : part de l'EBE ≈ 1/3) [C]
KAPPA_PRIX = 0.10       # hausse annuelle du prix de la VA des branches non industrielles par point d'écart de production
#                         de l'année précédente (pente de courbe de Phillips ; 0,05-0,2 dans la littérature) [L]
MU_IMPORT = 0.0         # élasticité des importations à la variation de l'écart de production (goulots, capacités) [L/H]
# ---- Version 0.7 : comportements (phase 3). Valeurs centrales ; plages et sources dans phase3/PARAMETRES (doc 15) ----
PSI_CHOMAGE = 0.3       # épargne de précaution : baisse de la consommation (%) par point de hausse du chômage [H/L]
PSI_TAUX = 0.2          # baisse de la consommation (%) par point de hausse du taux d'intérêt réel (l'année même) [L]
PART_D2_CONSO = 0.41    # V7-03 : part de D2 assise sur la consommation des ménages (0,13 / 0,319) [H]
ASYM_SALAIRES = 0.5     # rigidité salariale à la baisse : effet du chômage sur les salaires réduit de moitié quand le
#                         chômage est au-dessus du structurel (rigidité nominale à la baisse documentée en France) [L]
SEMI_ELAST_IS, PART_IS_MULTINAT = 0.8, 0.5   # transfert de bénéfices : semi-élasticité de la base de l'IS au taux (0,2-1,5,
#                         Heckemeyer-Overesch 2017 ; Beer-de Mooij-Liu 2020), appliquée à la part de l'IS payée par les groupes [L]
THETA_TRESORERIE = 0.10 # part des profits conservés (mesures) réinvestie par les entreprises contraintes en trésorerie
#                         (évaluations du CICE et des réformes de la fiscalité des dividendes : effets non détectés) [L/H]
ELAST_DELOC_ENERGIE = 0.15  # élasticité des parts importées des produits énergo-intensifs au prix relatif de l'énergie
#                         importée (écart à 2025) ; OCDE : −0,7 % d'emploi manufacturier pour +10 % de prix [L/H]
ENERGO_INTENSIFS = ("CPA_C17", "CPA_C20", "CPA_C23", "CPA_C24")
DEPENSE_ARE_BASE = 0.015  # allocations chômage (≈ 40 Md€) en part du PIB nominal de l'année de base, proportionnelles au nombre de
#                         chômeurs (stabilisateur automatique ; absent de la v0.6 malgré la documentation) [A]
PRODUITS_NM = ["CPA_L68A", "CPA_L68B", "CPA_O", "CPA_P", "CPA_Q86", "CPA_Q87_88"]
# Importations non concurrentes (audit de novembre 2026) : houille, pétrole et gaz bruts, produits raffinés, électricité
# et gaz distribué. Leur part importée par produit ne s'ajuste pas au facteur commun φ, et leur prix est exclu du prix
# relatif de l'équation d'importations : une hausse du prix de l'énergie importée ne crée pas de substitution vers la
# production nationale d'autres produits (avant correction : +1 point de PIB fictif pour un choc de +50 %).
NON_CONCURRENTS = ("CPA_B", "CPA_C19", "CPA_D")
DELAI_CAPACITES = 2      # années entre la décision d'investir et la mise en service d'une capacité industrielle (hypothèse D,
#                          ordre de grandeur des projets industriels : 18 mois à 4 ans)
# Lot 0 (déc. 2026) : reprise d'une simulation à partir de l'état de fin d'une année (accélération du calage, qui
# resimulait toutes les années antérieures à chaque itération). Variables locales de `simuler` qui constituent l'état
# (générées par analyse syntaxique de la fonction ; les grandes tables statiques, recalculées à l'identique par
# l'initialisation, et les fonctions locales sont exclues) et attributs du modèle modifiés pendant la simulation.
_NOMS_REPRISE = ('A', 'Ad', 'Am', 'C', 'C_cn', 'D', 'G_idx', 'H', 'IND', 'I_autres0', 'I_autres_B', 'I_br', 'I_cap', 'I_cap_br', 'I_cap_prod', 'I_men_B', 'I_new', 'I_tot', 'Imen', 'L_', 'M_B', 'M_cible', 'M_cn', 'Mtot', 'R', 'X', 'X_cn', 'Z_dem', '_', 'a', 'a_', 'a_ferm', 'alt', 'b', 'b_', 'b_pc', 'base_f', 'c_log', 'c_nom', 'ces_ref', 'cible_k', 'clu', 'clu1', 'cn', 'cn_1', 'conv_I', 'cout_usage0', 'croiss_m', 'cum_prod', 'dC', 'dIm', 'dM', 'dX', 'defl_nm', 'delta', 'delta_k', 'di', 'dk_t', 'dkq', 'dlpc_1', 'dlsmic', 'dlw', 'dlw_1', 'dn', 'dp', 'dpot_hist', 'e', 'e_B', 'e_rel', 'ecart', 'emploi', 'eps_cu', 'erel_hist', 'etat', 'ext', 'fact_eff', 'fact_imp', 'fbcf_br', 'fbcf_br_B', 'fp', 'fva', 'g1', 'g2', 'g_b', 'gap_hist', 'gap_t', 'gel', 'h', 'hb', 'hi', 'hist_idx', 'hist_vol', 'i_cap_vol', 'i_men_nom', 'idx', 'idx_ei', 'idx_en', 'idx_nom', 'idx_vol', 'imp_prod0', 'ind_B', 'ind_nom', 'it', 'k', 'k_agg', 'kappa', 'kappa_p', 'lam_w', 'lcible1', 'lcu', 'lo', 'loy', 'lpm_eff', 'lprel', 'lprel1', 'lq', 'lq1', 'lq2', 'lrc1', 'lsm', 'ly', 'm_cu', 'm_cu1', 'mk', 'mk_1', 'mk_t', 'mu_imp', 'n_br', 'n_new', 'n_nm', 'n_star', 'niv', 'nm', 'offre', 'p', 'p_', 'pa', 'part_ind', 'pc', 'pc_2', 'pc_idx', 'pci_b', 'phi', 'phi_', 'pi_idx', 'pib_n0', 'pib_vol', 'pm', 'pm_agg', 'pm_brut', 'pm_nc', 'pn', 'poste', 'pp', 'ppib_est', 'prev', 'prod_m', 'prog', 'pva', 'pva_m', 'pva_new', 'pva_prev', 'pva_prod', 'pw', 'px', 'px_idx', 'q_br', 'q_new', 'q_nm', 'q_nm_c', 'qm', 'r', 'rc', 'rdb', 'rdb_c', 'rdbr', 'rdbr1', 're', 'res', 'res_', 'res_l', 'rev_prim', 'rho', 'ri', 'rl', 'rm', 'rp', 'rr', 'rr0', 'rr_', 'rr_1', 'rr_t', 'rw', 'rx', 's_l', 's_m', 'sh', 'surcout_prod', 't', 'tau', 'tau0', 'th_', 'theta', 'theta_c', 'tuc_m', 'tucd_b', 'u_cur', 'u_new', 'u_prev', 'ugap', 'v', 'va_cap', 'va_cap_prec', 'va_cap_t', 'va_fut', 'va_fut_prec', 'va_prod', 'vam', 'vm', 'vm0', 'vol_m', 'w', 'w_', 'w_idx', 'w_new', 'wp_', 'wpub_t', 'x', 'x_B', 'y', 'z_ff', 'z_h')
_NOMS_REPRISE_SET = frozenset(_NOMS_REPRISE)
_ATTRS_REPRISE = ("A", "A_courant", "H", "_Z_hist", "_ecm_B", "_ecm_ref", "_hstar_B", "_pf_etat", "_rp0", "c_rev", "dem",
                  "gap_hist", "soc")
_ABSENT = object()


CAT = {"C": ["P3_S14"], "G": ["P3_S13", "P3_S15"], "I": ["P51G"], "S": ["P52", "P53"], "X": ["P6"]}


def _json(nom):
    return pd.Series(jsonstat_dict(json.loads((S.RACINE / "data" / "raw" / nom).read_text())))


def comptes_menages_apu():
    """Comptes des ménages (S14-S15) et des administrations publiques (S13), 1995-2025, M€ courants."""
    h = _json("eurostat_nasa_10_nf_tr_S14comp_FR.json")
    g = _json("eurostat_gov_10a_main_FR.json")
    dette = _json("eurostat_gov_10dd_edpt1_long_FR.json")
    an = range(1995, 2026)
    v = lambda s, *k: float(s.get(k, np.nan))  # noqa: E731
    men = pd.DataFrame({
        "d1": [v(h, "RECV", "D1", str(t)) - v(h, "PAID", "D1", str(t)) for t in an],
        "ebe": [v(h, "PAID", "B2A3G", str(t)) for t in an],
        "d4": [v(h, "RECV", "D4", str(t)) - v(h, "PAID", "D4", str(t)) for t in an],
        "d62": [v(h, "RECV", "D62", str(t)) - v(h, "PAID", "D62", str(t)) for t in an],
        "d7": [v(h, "RECV", "D7", str(t)) - v(h, "PAID", "D7", str(t)) for t in an],
        "d61": [v(h, "PAID", "D61", str(t)) - (v(h, "RECV", "D61", str(t)) if not np.isnan(v(h, "RECV", "D61", str(t))) else 0) for t in an],
        "d5": [v(h, "PAID", "D5", str(t)) for t in an],
        "rdb": [v(h, "PAID", "B6G", str(t)) for t in an]}, index=list(an))
    men["autres"] = men.rdb - (men.d1 + men.ebe + men.d4 + men.d62 + men.d7 - men.d61 - men.d5)
    apu = pd.DataFrame({k.lower(): [v(g, k, str(t)) for t in an] for k in
                        ["TR", "TE", "D2REC", "D5REC", "D61REC", "D62PAY", "P3", "D41PAY", "B9", "D1PAY", "P51G", "D632PAY"]}, index=list(an))
    apu["dette"] = [float(dette.get(str(t), np.nan)) for t in an]
    return men, apu


def emploi_total():
    pe = _json("eurostat_nama_10_pe_FR.json")
    an = range(1995, 2026)
    return pd.DataFrame({"emploi": [float(pe.get(("EMP_DC", str(t)), np.nan)) for t in an],
                         "salaries": [float(pe.get(("SAL_DC", str(t)), np.nan)) for t in an],
                         "population": [float(pe.get(("POP_NC", str(t)), np.nan)) for t in an]}, index=list(an))


@dataclass
class Exogenes:
    """Trajectoires exogènes (indices ou niveaux par année). Les valeurs absentes sont prolongées à l'identique."""
    demande_mondiale: pd.Series            # volume, indice
    prix_mondial: pd.Series                # prix des concurrents à l'exportation (indice)
    prix_import: pd.DataFrame              # indice de prix d'importation par produit (colonnes = produits A64)
    conso_publique: pd.Series              # volume, indice
    autres_investissements: pd.Series      # volume : FBCF des administrations, ISBLSM et branches non marchandes, hors ménages (v0.6)
    population_active: pd.Series           # milliers
    chomage_structurel: pd.Series          # %
    taux_long: pd.Series                   # %
    taux_is: pd.Series                     # %
    prestations_volume: pd.Series          # croissance en volume des prestations (hors chômage), indice
    duree_travail: pd.Series = None        # non utilisé en v0.1
    parts_importees: dict = field(default_factory=dict)   # réindustrialisation : {produit: facteur sur la part importée}
    parametres_alternatifs: dict = None    # analyse de sensibilité : {"debut", "params": {équation: Series}, "sigma", "phillips"}
    marges_branche: dict = None            # {branche: {année: log du supplément de prix de VA}} (contre-expertise : prix de marché
    #                                        de l'énergie produite en France, marges) ; persistant, sans rappel vers le coût
    reindustrialisation: dict = None       # {"produits": {produit: facteur final sur la part importée}, "debut": année,
    #                                        "duree": années de montée en charge, "surcout": surcoût relatif de la VA produite
    #                                        en France à la place des importations}
    mesure_menages: dict = None            # {"impots": ΔM€, "prestations": ΔM€} de la microsimulation (M10), indexés sur le PIB nominal
    fermeture_offre: float = 0.0           # ρ : part annuelle de l'écart de chômage résorbée (0 = modèle de demande pur)
    emploi_additionnel: pd.Series = None   # emplois (milliers) hors équations de branche : seniors maintenus en emploi (M9)
    ajust_prestations: pd.Series = None    # variation des prestations versées aux ménages (M€ courants), ex. pensions (M9)
    patrimoine_endogene: bool = False      # revenus du patrimoine des ménages par équations estimées (sinon ∝ PIB nominal)
    theta_import: float = None             # part des variations de prix d'importation répercutée l'année même (défaut : estimée)
    phi_impose: pd.Series = None           # facteur commun des parts importées imposé (repris d'un compte central)
    choc_salaire: pd.Series = None         # hausse exogène du salaire (log), par année
    taux_cotisations: pd.Series = None     # taux apparent de cotisations sociales (si mesure)
    autres_depenses_pib: pd.Series = None  # dépenses publiques hors consommation, prestations et intérêts, en part du PIB (mesures)
    productivite: pd.Series = None         # écart à la tendance de productivité par tête des branches (points de log par an)
    lpgf: pd.Series = None                 # v0.7 : log de la productivité globale des facteurs de la référence (bloc d'offre) ;
    #                                        None = fermeture sur l'écart de chômage (v0.6, utilisée pour caler la référence)
    fermeture_mode: str = "production"     # "production" (v0.7) ou "chomage" (v0.6)
    base_ir_reference: dict = None         # refonte v2 : base réelle par actif de la référence (progressivité en écart)
    retention_seniors: bool = False        # refonte v2 (V2-02) : voir Modele._extra
    va_seniors: float = None               # refonte v2 (V2-04) : productivité relative des seniors maintenus (None : VA non comptée)
    fermeture_ecart: float = None          # refonte v2 (p5) : vitesse ρ de la fermeture EN ÉCART À LA RÉFÉRENCE. La trajectoire
    #                                        de référence garde sa fermeture calibrée (supplément Z de référence, exogène dans la
    #                                        variante) ; la variante ajoute ρ × Σ [(u − u*) − (u − u*)_réf] (u* endogène).
    #                                        Requiert z_reference, u_reference, ustar_reference (posés par m23.evaluer).
    z_reference: dict = None
    u_reference: dict = None
    postes_publics: pd.Series = None    # L2-G2 : postes publics supprimés (−) ou créés (+), milliers, écart à la référence
    nnm_reference: dict = None   # D2 : emploi non marchand de la référence (fermeture « marchand »)
    capital_reference: dict = None   # L2-F1 : stocks de capital de la référence (M44)
    coupe_investissement_public: dict = None   # L2-F1 : coupes de FBCF publique imposées par une règle (M€ de base)
    rd_additionnelle: dict = None    # L2-F1 : R&D additionnelle des mesures (M€ de base)
    ustar_ajout: dict = None         # lot 3 : décalage du chômage structurel par les inadéquations de métiers (M45, points)
    ustar_reference: dict = None
    lpot_ref: pd.Series = None             # v0.7 : log du PIB potentiel de la référence (anticipation des chocs d'offre)
    lk_ref: pd.Series = None               # v0.7 : log du capital marchand de la référence (emploi de long terme)
    ly_ref: pd.Series = None               # v0.7 : log du PIB de la référence
    kappa_prix: float = None               # pente de Phillips sur les prix (défaut KAPPA_PRIX)
    mu_import: float = None                # effet des goulots sur les importations (défaut MU_IMPORT)
    comportements: dict = None             # v0.7 : surcharges des paramètres de comportement {"PSI_CHOMAGE": x, ...}
    ancrage: int = None                    # année d'ancrage : les termes de rappel (correction d'erreur) des équations sont
    #                                        mesurés par rapport à leur valeur de cette année (l'écart à l'équilibre estimé
    #                                        constaté alors est supposé durable) ; None = équilibre estimé
    niveaux: dict = None                   # mesures en niveau (voir _niv)
    taux_court: pd.Series = None           # v0.9 : taux à 3 mois (%), courbe des émissions (dette par cohortes) ; None :
    #                                        taux long − écart court-long moyen des 5 années précédant l'origine
    ces_ref: dict = None                   # v0.9 : capital et emploi structurel de référence (anticipation, potentiel CES)
    subvention_salaires: pd.Series = None  # v0.9 : taux de subvention sur les rémunérations (CICE, D391), part de D1 marchand
    gel: dict = None                       # v0.9 (phase 4.1) : boucles gelées sur une trajectoire de référence (voir
    #                                        Modele.trajectoires_gel) : "C", "prix_salaires", "emploi", "Z"
    subvention_en_depense: bool = False    # v0.9 : ajouter la subvention aux dépenses publiques (mesure nouvelle ; en backtest
    #                                        elle est déjà dans les autres dépenses observées)
    taux_is_apparent: pd.Series = None     # phase 4.3 : taux apparent de l'IS de S11 observé (rétrosimulation conditionnelle :
    #                                        politique fiscale observée, assiette comprise) ; None : rapport des taux légaux
    variante_societes: dict = None         # phase 4.3 : variantes du compte des sociétés (M21.VARIANTES : "phi_dette", "mu_taux",
    #                                        "div_lissage", "fiscalite_dividendes")
    taux_prive_menages: pd.Series = None   # phase 5 (M24) : taux de financement des ménages (%) dans l'équation de consommation
    #                                        (terme de taux réel) ; None : taux long (comportement antérieur)
    taux_prive_entreprises: pd.Series = None  # phase 5 (M24) : taux de financement des sociétés (%) dans le coût d'usage ;
    #                                        None : taux long
    regime_hook: object = None             # phase 5 (M23) : objet appelé au début de chaque année simulée,
    #                                        hook(modele, exogenes, t, resultats_precedents) ; applique une règle de
    #                                        politique économique (effort budgétaire) à partir des seules années passées
    calage: dict = None                    # termes de calage par année (compte de référence recalé sur l'observé) :
    #   "c", "x", "m", "investissement", "emploi", "prix", "salaire" : ajout au taux de croissance (log) de l'équation ;
    #   "recettes", "depenses" : ajout en points de PIB ; "dette" : ajustement stock-flux (M€)


def _par(ex, nom):
    """Paramètre de comportement v0.7 (surchargé par ex.comportements pour les analyses de sensibilité)."""
    c = getattr(ex, "comportements", None) or {}
    return c.get(nom, globals()[nom])


def _taux_prive(ex, nom, t, defaut=None):
    """Phase 5 (M24) : taux de financement privé de l'année t s'il est fourni, sinon taux long (comportement antérieur)."""
    s = getattr(ex, nom, None)
    if s is not None and t in s.index:
        return float(s[t])
    return float(ex.taux_long.get(t, ex.taux_long.iloc[-1] if defaut is None else defaut))


def _niv(ex, k, t) -> float:
    """Mesure en niveau (`Exogenes.niveaux[k]`, série par année ; 0 si absente) :
    "prix_conso" : écart (log) du prix de la consommation dû à une taxe (TVA, carbone) ;
    "impots_produits" : variation relative des impôts sur les produits ; "salaire_public" : variation relative de la
    rémunération par agent public (point d'indice)."""
    c = getattr(ex, "niveaux", None)
    if not c or k not in c:
        return 0.0
    return float(c[k].get(t, 0.0))


def _part_calage_emploi(ex, b, t) -> float:
    """Après l'année d'ancrage, le terme de calage de l'emploi (écart entre l'emploi du modèle et la cible de chômage)
    est porté par les branches hors industrie manufacturière, dont l'emploi a expliqué l'essentiel de l'écart
    2019-2025 ; l'emploi industriel suit ses propres équations."""
    a = getattr(ex, "ancrage", None)
    return 0.0 if (a is not None and t > a and b.startswith("C")) else 1.0


def _cal(ex, k, t) -> float:
    """Terme de calage de l'année t (0 si absent)."""
    c = getattr(ex, "calage", None)
    if not c or k not in c:
        return 0.0
    return float(c[k].get(t, 0.0))


class Modele:
    def __init__(self, base: int, fin_estimation: int | None = None):
        self.B = base
        fe = min(2019, base) if fin_estimation is None else fin_estimation
        self.tables = m5.charger_tables()
        self.T = m5.TableES(self.tables, base)
        self.P = list(self.T.actifs)
        self.panel = S.panel_branches()
        self.macro = S.macro()
        self.panel_cout = self.panel
        if SPEC["cout_travail"] == "net_subventions":
            # v0.9 : coût du travail supporté par l'employeur = D1 − subventions sur les rémunérations (CICE)
            sv = taux_subvention_salaires()
            self.panel_cout = self.panel.copy()
            f_ = 1 - self.panel_cout.annee.map(sv).fillna(0.0)
            for c_ in ("wb", "cs"):
                if c_ in self.panel_cout:
                    self.panel_cout[c_] = self.panel_cout[c_] * f_
        self.eq = E.toutes(self.panel_cout, self.macro, E.DEBUT, fe)
        self.fe = fe
        if SPEC["prix_va"] == "ci_hausse":
            # phase 4.2 : prix de VA + effet des hausses de coûts intermédiaires (M18 V4), estimé jusqu'à l'origine
            import m18_prix as M18
            self._pva_panel = M18.panel_va(pm7=self.panel_cout)
            self.eq["prix_va"].res = M18.estimer_va(self._pva_panel, "V4 hausses seules", 1998, fe)
        if SPEC["prix_va"] == "frontiere":
            import m18_prix as M18
            self._pf_panel = M18.panel_frontiere(self.panel_cout)
            self.eq["prix_va"].res = M18.estimer_frontiere(self._pf_panel, 1998, fe)
            self._theta_b = self._pf_panel.groupby("branche").theta_b.first().to_dict()
        if SPEC["salaires"] == "brut":
            # phase 4.2 : même équation que la v0.9 (cible : part des salaires en prix de VA), estimée sur les rémunérations
            # brutes D1 (la v0.9 l'estimait sur le coût net du CICE : mauvais concept pour un salaire)
            import m19_salaires as M19
            self._w_donnees = M19.donnees(self.panel, self.macro)
            self.eq["salaires"].res = M19.estimer(self._w_donnees, "W0 M7 (v0.9)", 1998, fe)
        if SPEC["salaires"] in ("cible_conso", "cible_conso_smic"):
            # phase 4.2 : équation de salaires M19 (rémunérations brutes D1 par salarié), estimée jusqu'à l'origine
            import m19_salaires as M19
            self._w_donnees = M19.donnees(self.panel, self.macro)
            nom = "W4 cible prix conso" if SPEC["salaires"] == "cible_conso" else "W6 cible prix conso + SMIC"
            self.eq["salaires"].res = M19.estimer(self._w_donnees, nom, 1998, fe)
        self.theta = float(self.eq["transmission"].lr["part transmise l'année même θ"])
        self.men, self.apu = comptes_menages_apu()
        self.eq["revenus_d4"] = E.revenus_menages(self.macro, self.men, "d4", E.DEBUT, fe)
        self.eq["revenus_ebe"] = E.revenus_menages(self.macro, self.men, "ebe", E.DEBUT, fe)
        self.men, self.apu = comptes_menages_apu()
        self.emp = emploi_total()
        self._preparer()

    # ---------------------------------------------------------------------------------------------------------------
    def _preparer(self):
        T, P = self.T, self.P
        n = len(P)
        self.x0 = T.x[P].to_numpy()
        self.Ad0 = T.Zd.loc[P, P].to_numpy() / self.x0
        self.Am0 = T.Zm.loc[P, P].to_numpy() / self.x0
        self.va0 = T.va.loc[P, "B1G"].to_numpy()
        self.tx0 = T.t[P].to_numpy()
        self.av = (self.va0) / self.x0                        # VA par unité produite
        self.at = self.tx0 / self.x0                          # impôts nets sur les produits (consommés) par unité
        self.Fd = {k: T.Fd.loc[P, c].sum(axis=1).to_numpy() for k, c in CAT.items()}
        self.Fm = {k: T.Fm.loc[P, c].sum(axis=1).to_numpy() for k, c in CAT.items()}
        self.tot = {k: self.Fd[k].sum() + self.Fm[k].sum() for k in CAT}
        self.struct = {k: (self.Fd[k] + self.Fm[k]) / self.tot[k] for k in CAT}
        self.part_imp = {k: np.divide(self.Fm[k], self.Fd[k] + self.Fm[k], out=np.zeros(n), where=(self.Fd[k] + self.Fm[k]) > 0) for k in CAT}
        Atot = self.Ad0 + self.Am0
        self.Atot = Atot
        self.part_imp_ci = np.divide(self.Am0, Atot, out=np.zeros_like(Atot), where=Atot > 0)
        self.concurrent = np.array([0.0 if p in NON_CONCURRENTS else 1.0 for p in self.P])
        imp0 = self.Am0 @ self.x0 + sum(self.Fm[k] for k in CAT)
        self.poids_pm_nc = imp0 * self.concurrent / (imp0 * self.concurrent).sum()   # pondération du prix des importations concurrentes
        # branche de chaque produit
        inv = {p: b for b, ps in S.VERS_A64.items() for p in ps}
        self.br_prod = np.array([inv.get(p, "NM") for p in P])
        self.BR = S.BRANCHES
        # historiques des branches
        pn = self.panel.set_index(["branche", "annee"])
        self.hist = {b: pn.loc[b] for b in self.BR}
        pc_ = self.panel_cout.set_index(["branche", "annee"])
        self.hist_cout = {b: pc_.loc[b] for b in self.BR}      # v0.9 : coût net des subventions (= hist en v0.8)
        # parts de valeur ajoutée des produits dans chaque branche (pour l'emploi : q de branche = VA des produits)
        B = self.B
        self.q_obs_B = {b: self.hist[b].q[B] for b in self.BR}
        self.va_br0 = {b: self.va0[self.br_prod == b].sum() for b in self.BR + ["NM"]}
        em = self.emp
        self.n_nm0 = em.emploi[B] - sum(self.hist[b].n[B] for b in self.BR)
        self._caler()
        m = self.macro
        self.w0 = None

    # ---------------------------------------------------------------------------------------------------------------
    def _caler(self, nb_annees=5):
        """Constantes de branche recalées sur les résidus moyens des dernières années observées (hors 2020-2021), au lieu
        d'extrapoler les effets fixes et tendances estimés sur 1997-2019 (« calage des résidus »).
        Emploi : la tendance de productivité de chaque branche devient un paramètre explicite g_b (croissance moyenne de
        la productivité par tête sur les 8 dernières années observées hors 2020-2021), modifiable en scénario."""
        B = self.B
        ans = [t for t in range(B - 12, B + 1) if t not in (2020, 2021)][-nb_annees:]
        ans_g = [t for t in range(B - 10, B + 1) if t not in (2020, 2021, 2022)][-8:]
        re, rp, ri = (self.eq[k].res.params for k in ("emploi", "prix_va", "investissement"))
        self.c_emp, self.c_prix, self.c_inv, self.g_prod = {}, {}, {}, {}
        # taux d'utilisation des capacités (industrie manufacturière, enquête Insee) : niveau de base, moyenne de
        # référence 1995-2019 et croissance tendancielle de la capacité à capital donné (g_cap)
        TUC = S.tuc()
        self.tuc_moy = TUC.loc[1995:2019].mean()
        self.tuc_B, self.g_cap = {}, {}
        for b, grp in S.TUC_BRANCHE.items():
            h = self.hist[b]
            serie = TUC[grp]
            self.tuc_B[b] = float(serie[B])
            self.g_cap[b] = float(np.mean([np.log(h.q[t] / h.q[t - 1]) - np.log(h.k[t - 1] / h.k[t - 2]) - np.log(serie[t] / serie[t - 1])
                                           for t in ans_g]))
        tucd = lambda b, t: float(TUC.loc[t, S.TUC_BRANCHE[b]] - self.tuc_moy[S.TUC_BRANCHE[b]]) if b in S.TUC_BRANCHE else 0.0  # noqa: E731
        for b in self.BR:
            h = self.hist[b]
            ln, lq, lpva, li, lk = np.log(h.n), np.log(h.q), np.log(h.va_cp / h.q), np.log(h.i), np.log(h.k)
            lcn = np.log(self.hist_cout[b].wb / h.ns)
            lclu = lcn + ln - lq
            if SPEC["demande_travail"] == "ces_heures":
                # CPO de la CES (progrès technique E augmentant le travail, heures H, durée par tête d = H/N) :
                #   ln H = ln q − σ ln(c_h/p_va) − (1−σ) ln E   ⇒   ln N = ln q − σ ln(c_n/p_va) − (1−σ)(ln E + ln d)
                # Tendance de long terme de la cible en personnes : g = (1−σ)(g_E + g_d), avec (1−σ) g_E estimé sur la
                # fenêtre par Δln(q/H) − σ Δln(c_h/p_va), et g_d = 0 hors décision (durée par tête constante).
                lh, lch = np.log(h.h), np.log(self.hist_cout[b].wb / h.hs)
                g = float(np.mean([(lq[t] - lq[t - 1]) - (lh[t] - lh[t - 1]) - E.SIGMA_TRAVAIL * ((lch[t] - lpva[t]) - (lch[t - 1] - lpva[t - 1]))
                                   for t in ans_g]))
            else:
                g = float(np.mean([(lq[t] - lq[t - 1]) - (ln[t] - ln[t - 1]) for t in ans_g]))
            self.g_prod[b] = g
            res_e, res_p, res_i = [], [], []
            for t in ans:
                z = ln[t - 1] - lq[t - 1] + E.SIGMA_TRAVAIL * (lcn[t - 1] - lpva[t - 1]) + g * (t - 1 - B)
                res_e.append((ln[t] - ln[t - 1]) - (re["dlq"] * (lq[t] - lq[t - 1]) + re["dlq_1"] * (lq[t - 1] - lq[t - 2])
                                                   + re["dlh_1"] * (ln[t - 1] - ln[t - 2]) + re["ecm_1"] * z))
                z_h = 0.0
                if "z_ci_h" in rp:
                    zz = self._pva_panel[(self._pva_panel.branche == b) & (self._pva_panel.annee == t)].z_ci_h
                    z_h = float(zz.iloc[0]) if len(zz) and zz.notna().all() else 0.0
                if "ecm_f" in rp:   # phase 4.2 : frontière des prix de facteurs
                    th = self._theta_b[b]
                    lck1 = np.log(h.pi[t - 1] * h.k[t - 2] / h.q[t - 1])
                    ecm_t = rp["ecm_f"] * (lpva[t - 1] - th * lclu[t - 1] - (1 - th) * lck1)
                else:
                    ecm_t = rp["ecm_1"] * (lpva[t - 1] - lclu[t - 1])
                res_p.append((lpva[t] - lpva[t - 1]) - (rp["dlclu"] * (lclu[t] - lclu[t - 1]) + rp["dlq"] * (lq[t] - lq[t - 1])
                                                       + rp.get("tucd", 0.0) * tucd(b, t) + ecm_t
                                                       + rp.get("z_ci_h", 0.0) * z_h))
                res_i.append((li[t] - li[t - 1]) - (ri["dlq"] * (lq[t] - lq[t - 1]) + ri["dlq_1"] * (lq[t - 1] - lq[t - 2])
                                                   + ri["li_1"] * li[t - 1] + ri["lk_1"] * lk[t - 1] + ri["lq_1"] * lq[t - 1]))
            self.c_emp[b], self.c_prix[b], self.c_inv[b] = map(lambda v: float(np.mean(v)), (res_e, res_p, res_i))

    # ---- v0.9 : non marchand par sous-branche et salaire public ---------------------------------------------------
    NM_GROUPES = {"L": ["CPA_L68B"], "O": ["CPA_O"], "P": ["CPA_P"], "Q86": ["CPA_Q86"], "Q87_Q88": ["CPA_Q87_88"]}

    def _preparer_nm(self):
        """Emploi de base et productivité par tête tendancielle (8 ans avant l'origine, comptes nationaux A64) des
        sous-branches non marchandes. Les loyers imputés (L68A) n'ont pas d'emploi. L'emploi des sous-branches est recalé
        sur l'emploi non marchand total du modèle (écart de champ : emploi total − branches marchandes)."""
        if hasattr(self, "_nm"):
            return self._nm
        B = self.B
        L = lambda f: pd.Series(jsonstat_dict(json.loads((S.RACINE / "data" / "raw" / f).read_text())))  # noqa: E731
        va, e = L("eurostat_nama_10_a64_FR.json"), L("eurostat_nama_10_a64_e_FR.json")
        ser = lambda s_, u, b, i: pd.Series({int(t_): v for (uu, bb, ii, t_), v in s_.items() if uu == u and bb == b and ii == i}).sort_index()  # noqa: E731
        ans_g = [t_ for t_ in range(B - 10, B + 1) if t_ not in (2020, 2021, 2022)][-8:]
        gr = {}
        for g_, prods in self.NM_GROUPES.items():
            code = {"L": "L", "O": "O", "P": "P", "Q86": "Q86", "Q87_Q88": "Q87_Q88"}[g_]
            n_ = ser(e, "THS_PER", code, "EMP_DC")
            q_ = ser(va, "CLV15_MEUR", "L68B" if g_ == "L" else code, "B1G") if g_ != "L" else ser(va, "CLV15_MEUR", "L", "B1G") - ser(va, "CLV15_MEUR", "L68A", "B1G")
            prod = np.log(q_ / n_)
            gr[g_] = {"n0": float(n_[B]), "g": float(np.mean([prod[t_] - prod[t_ - 1] for t_ in ans_g])),
                      "idx": np.array([p_ in prods for p_ in self.P]),
                      "va0": float(self.va0[np.array([p_ in prods for p_ in self.P])].sum())}
        tot = sum(v["n0"] for v in gr.values())
        for v in gr.values():
            v["n0"] *= float(self.n_nm0) / tot
        self._nm = gr
        return gr

    def _preparer_salaire_public(self):
        """Dérive réelle tendancielle du salaire public par tête (rémunérations des APU / emploi non marchand, déflatées
        par les prix à la consommation de l'année précédente), moyenne des 8 années précédant l'origine."""
        if hasattr(self, "_wpub"):
            return self._wpub
        B, a, m, em = self.B, self.apu, self.macro, self.emp
        nm = em.emploi - sum(self.hist[b].n for b in self.BR)
        wp = a.d1pay / nm
        ans_g = [t_ for t_ in range(B - 10, B + 1) if t_ not in (2020, 2021, 2022)][-8:]
        drift = float(np.mean([np.log(wp[t_] / wp[t_ - 1]) - np.log(m.p_c[t_ - 1] / m.p_c[t_ - 2]) for t_ in ans_g]))
        self._wpub = {"derive": drift, "part": float(a.d1pay[B] / self.men.d1[B])}
        return self._wpub

    def _idx_w_public(self, A, t, w):
        """Indice (base B) du salaire par tête des emplois non marchands : instrument v0.9, ou salaire marchand (v0.8)."""
        return A["wpub"][t] if SPEC["salaire_public"] == "instrument" else w / A["w"][self.B]

    def _idx_masse(self, A, t, w, n_br, n_nm, extra=0.0):
        """Indice (base B) de la masse salariale totale. v0.8 : salaire marchand × emploi total. v0.9 : marchand et non
        marchand pondérés par la part des rémunérations publiques dans les rémunérations reçues par les ménages."""
        B = self.B
        if SPEC["salaire_public"] != "instrument":
            return (w / A["w"][B]) * ((sum(n_br.values()) + n_nm + extra) / A["emploi"][B])
        sp = self._preparer_salaire_public()["part"]
        nm_B = A["emploi"][B] - float(self.n_nm0)
        return (1 - sp) * (w / A["w"][B]) * (sum(n_br.values()) + extra) / nm_B + sp * A["wpub"][t] * n_nm / float(self.n_nm0)

    def _charge_cohortes(self, t, niv, ex, pc, A, deficit=None):
        """v0.9 : charge d'intérêts de l'année t par le portefeuille de cohortes (M17). Le portefeuille de l'année t − 1 est
        copié à chaque itération du point fixe ; le besoin de financement est le déficit de l'itération précédente."""
        import copy
        import m17_dette as D
        B = self.B
        if not hasattr(self, "_pf0"):
            lt, st = D.taux_observes()
            infl = 100 * (self.macro.p_c / self.macro.p_c.shift(1) - 1)
            self._pf0 = D.initialiser_historique(self.apu.dette, B, lt, st, duree_cible=DUREE_VIE_DETTE, inflation=infl,
                                                 charge_observee=self.apu.d41pay)
            ecart = [float(lt[a] - st[a]) for a in range(B - 4, B + 1) if a in lt.index and a in st.index]
            self._pf0.ecart_court_long = float(np.mean(ecart)) if ecart else 1.5
        base = self._pf_etat.get(t - 1, self._pf0)
        P = copy.deepcopy(base)
        lg = max(float(ex.taux_long.get(t, ex.taux_long.iloc[-1])), -1.0)
        if ex.taux_court is not None and t in ex.taux_court.index:
            ct = float(ex.taux_court[t])
        else:
            ct = lg - self._pf0.ecart_court_long
        P.infl = pd.concat([P.infl, pd.Series({t: 100 * (pc / A["pc"][t - 1] - 1)})]) if len(P.infl) else pd.Series({t: 100 * (pc / A["pc"][t - 1] - 1)})
        P.infl = P.infl[~P.infl.index.duplicated(keep="last")]
        if deficit is None:
            deficit = -niv.get(("solde", t), niv.get(("solde", t - 1), 0.0))
        res = P.avancer(t, deficit, ct, lg)
        self._pf_etat[t] = P
        return res["charge"]

    def trajectoires_gel(self, annees):
        """v0.9 (phase 4.1) : trajectoires de la dernière simulation, pour geler des boucles dans une variante.
        À appeler juste après `simuler` sur la référence."""
        H, A = self.H, self.A_courant
        return {"C": {t: A["C"][t] for t in annees}, "Z": {t: self._Z_hist[t] for t in annees},
                "prix_salaires": {"w": {t: A["w"][t] for t in annees}, "pva": {b: {t: H[b]["pva"][t] for t in annees} for b in self.BR}},
                "emploi": {b: {t: H[b]["n"][t] for t in annees} for b in self.BR}}

    def _prix_ci_branches(self, pp, pm):
        """Phase 4.2 : indice (base 1) du prix des consommations intermédiaires de chaque branche marchande : coûts
        unitaires en intrants domestiques (prix de production) et importés (prix d'importation), coefficients techniques
        de l'année de base, pondérés par les CI des produits de la branche."""
        if not hasattr(self, "_ci_w"):
            ci_k = (self.Ad0.sum(axis=0) + self.Am0.sum(axis=0))
            self._ci_w = ci_k * self.x0
            un = np.ones(len(self.P))
            pp0 = self._prix(np.ones(len(self.P)), un)
            self._pci0 = (pp0 @ self.Ad0 + un @ self.Am0) / np.where(ci_k > 0, ci_k, 1.0)
            B = self.B
            self._levier_ci = {b: float((self.hist[b].y_cp[B] - self.hist[b].va_cp[B]) / self.hist[b].va_cp[B]) for b in self.BR}
        ci_k = (self.Ad0.sum(axis=0) + self.Am0.sum(axis=0))
        pci_k = (pp @ self.Ad0 + pm @ self.Am0) / np.where(ci_k > 0, ci_k, 1.0) / np.where(self._pci0 > 0, self._pci0, 1.0)
        return {b: float((self._ci_w[self.br_prod == b] * pci_k[self.br_prod == b]).sum() / max(self._ci_w[self.br_prod == b].sum(), 1e-9))
                for b in self.BR}

    def _lck(self, b, t, A, H):
        """Phase 4.2 : ln du coût du capital par unité de VA (prix de l'investissement × K_{t−1} / q_t), branche b, année t.
        Observé jusqu'à l'année de base ; ensuite prix de l'investissement de la branche à l'année de base × indice
        simulé du prix de l'investissement (agrégé)."""
        h, B = self.hist[b], self.B
        pi_t = float(h.pi[t]) if t <= B else float(h.pi[B]) * A["pi_idx"][t] / A["pi_idx"].get(B, 1.0)
        return float(np.log(pi_t * H[b]["k"][t - 1] / H[b]["q"][t]))

    def _coin_cout(self, ex, t):
        """v0.9 : rapport (1 − s_t)/(1 − s_B) entre coût du travail employeur et rémunérations, s = taux de subvention sur
        les rémunérations (CICE). 1 si aucune subvention n'est renseignée (v0.8)."""
        sv = getattr(ex, "subvention_salaires", None)
        if sv is None:
            return 1.0
        return (1 - float(sv.get(t, 0.0))) / (1 - float(sv.get(self.B, 0.0)))

    def g_efficience(self):
        """Croissance tendancielle de l'efficience du travail E (agrégée, pondérée par l'emploi de base) : g_E = g/(1−σ)."""
        w = {b: float(self.hist[b].n[self.B]) for b in self.BR}
        return sum(self.g_prod[b] * w[b] for b in self.BR) / sum(w.values()) / (1 - E.SIGMA_TRAVAIL)

    def ln_potentiel_ces(self, t, k_agg, n_star, q_nm, n_nm, choc_e=0.0):
        """v0.9 : log du PIB potentiel (hors constante de calage `lpgf`, qui devient un niveau de calage).
        VA marchande potentielle : CES normalisée au point de base (Klump, McAdam, Willman 2007),
            Q*/Q0 = [π0 (K/K0)^ρ + (1−π0) (E H*/(E0 H0*))^ρ]^(1/ρ),  ρ = (σ−1)/σ,
        π0 = part du capital (ALPHA_K), E l'efficience du travail (tendance g_E issue de la demande de travail, cohérente
        par construction), H* les heures marchandes structurelles = (N* − N_nm) × durée par tête (constante, sauf
        décision : `cum_duree`). VA non marchande : volume simulé, sans écart (pas de fonction de production, comme FR-BDF)."""
        B, sig = self.B, E.SIGMA_TRAVAIL
        rho = (sig - 1) / sig
        if not hasattr(self, "_ces0"):
            self._ces0 = {"k0": sum(float(self.hist[b].k[B - 1]) for b in self.BR), "gE": self.g_efficience(),
                          "s_m": sum(self.va_br0[b] for b in self.BR) / sum(self.va_br0.values())}
        c = self._ces0
        hstar = max(n_star - n_nm, 1.0) / self._hstar_B
        eff = np.exp(c["gE"] * (t - B) + choc_e)       # chantier A : choc_e = choc d'efficience cumulé (option « efficience »)
        idx_m = (ALPHA_K * (k_agg / c["k0"]) ** rho + (1 - ALPHA_K) * (eff * hstar) ** rho) ** (1 / rho)
        idx = c["s_m"] * idx_m + (1 - c["s_m"]) * q_nm / self.va_br0["NM"]
        return float(np.log(self.macro.pib[B] * idx))

    def _offre_exogene(self, ex, a, cum_prod, u_star, n_nm) -> float:
        """Chantier A (L2-02) : composante d'offre EXOGÈNE de l'écart du PIB potentiel de long terme (capital ajusté) à la
        référence du même régime, année a (log) : productivité (choc d'efficience π sur la VA marchande, part s_m ; π sur
        le total en convention « brut ») + emploi structurel marchand (population active `pa_base` → actuelle, chômage
        structurel de référence → endogène), pondéré par s_m. Exclut le capital et le volume non marchand (endogènes à
        la demande). Nulle dans la trajectoire de référence."""
        s_m = sum(self.va_br0[b] for b in self.BR) / sum(self.va_br0.values())
        d_prod = s_m * cum_prod if SPEC["choc_productivite"] == "efficience" else cum_prod
        pa = float(ex.population_active[a])
        base = getattr(ex, "pa_base", None)
        pa0 = float(base[a]) if base is not None and a in base.index else pa
        us = u_star(a)
        us0 = float(ex.ustar_reference[a]) if ex.ustar_reference and a in ex.ustar_reference else us
        ns, ns0 = pa * (1 - us / 100), pa0 * (1 - us0 / 100)
        d_lab = float(np.log(max(ns - n_nm, 1.0) / max(ns0 - n_nm, 1.0)))
        return float(d_prod + s_m * d_lab)

    def _ecart_offre(self, ex, t, cum_prod, u_star, hist_vol):
        """Chantier A (L2-02) : écart d'offre non encore réalisé par la demande, connu au début de l'année t (données de
        t − 1). Écart de production en écart à la référence du même régime, mesuré par le marché du travail (loi d'Okun,
        mêmes grandeurs que la fermeture Z) : −OKUN × [(u − u*) − (u − u*)_réf] ; seule la part de même signe que la
        composante d'offre exogène s, et bornée par elle, est retenue :
            ĝ = clip(OKUN/100 × [(u − u*) − (u − u*)_réf], [min(0, s), max(0, s)]).
        Choc de demande pur (s = 0) : ĝ = 0 (l'investissement et la consommation suivent la production et le revenu
        effectifs, comme en p8). Choc d'offre favorable : ĝ > 0 tant que le chômage reste au-dessus de celui de la
        référence. Renvoie (ĝ, s)."""
        a = t - 1
        if ex.u_reference is None or ex.ustar_reference is None or a <= self.B or a not in ex.u_reference or a not in hist_vol:
            return 0.0, 0.0
        s_ = self._offre_exogene(ex, a, cum_prod, u_star, hist_vol[a]["n_nm"])
        if abs(s_) <= TOL_OFFRE:
            return 0.0, 0.0
        g1 = (hist_vol[a]["u"] - u_star(a)) - (float(ex.u_reference[a]) - float(ex.ustar_reference[a]))
        return float(np.clip(OKUN / 100 * g1, min(0.0, s_), max(0.0, s_))), s_

    def _deplacement_ws(self, ex, t) -> float:
        """Refonte v2 : déplacement (log) de la cible de long terme du coût salarial par les déterminants de la courbe WS :
        coin socio-fiscal (élasticité SIGMA_W) et SMIC relatif (`smic_ws`, élasticité déjà appliquée par la traduction)."""
        if SPEC["marche_travail"] != "ws":
            return 0.0
        return SIGMA_W * _niv(ex, "coin_socio_fiscal", t) + _niv(ex, "smic_ws", t)

    def beta_ws(self) -> float:
        """Semi-élasticité de long terme du salaire au chômage implicite de l'équation de salaire estimée :
        Δln w = … + γ (u − u*) + λ (ln part − cible) ⇒ à l'équilibre ln part − cible = −(γ/λ)(u − u*), β = γ/λ > 0
        (par point de chômage). Mésange 2017 : 0,018."""
        if SPEC.get("beta_ws_fixe"):      # mandat Z (14 déc. 2026) : paramètre B découplé de la sensibilité conjoncturelle γ
            return float(SPEC["beta_ws_fixe"])
        lam = float(self.eq["salaires"].res.params["ecm_c_1" if SPEC["salaires"] in ("cible_conso", "cible_conso_smic") else "ecm_1"])
        return E.PHILLIPS / lam

    def decalage_ustar(self, ex, t) -> float:
        """Refonte v2 : écart du chômage structurel (points) dû aux déterminants WS : Σ/β."""
        # V7-PA-04 (audit V7) : au-dessus du chômage structurel, l'équation de salaire réduit l'effet du chômage
        # (ASYM_SALAIRES) ; la pente effective est β × ASYM, cohérente avec la cible de la fermeture
        b_eff = self.beta_ws() * (_par(ex, "ASYM_SALAIRES") if SPEC.get("ustar_asymetrie", True) else 1.0)
        d = self._deplacement_ws(ex, t) / b_eff
        return _crochet("decalage_ustar", d, locals()) if SPEC["mecanismes"] else d

    def _ecart_initial(self, theta, recul=4):
        T, B = self.tables, self.B
        e = np.zeros(len(self.P))
        for t in range(B - recul + 1, B + 1):
            g = []
            for p in self.P:
                c = float(T["OFFRE"].get(("P7", p, str(t)), np.nan)); y = float(T["OFFRE_PYP"].get(("P7", p, str(t)), np.nan))
                g.append(np.log(c / y) if (c > 50 and y > 0) else np.log(self.macro.p_m[t] / self.macro.p_m[t - 1]))
            g = np.array(g)
            # e_t = ln pm_eff_t − ln pm_t ; pm_t = pm_{t−1} e^g ; pm_eff suit avec le coefficient θ
            e = (1 - theta) * (e - g)
        return e

    # ---------------------------------------------------------------------------------------------------------------
    def _leontief(self, phi, fact_imp):
        """Production et importations pour une demande finale par catégorie (volumes, prix de base)."""
        n = len(self.P)
        phi_p = 1.0 + (phi - 1.0) * self.concurrent            # φ ne s'applique qu'aux importations concurrentes
        pim = np.clip(self.part_imp_ci * phi_p[:, None] * fact_imp[:, None], 0, 1)
        Am = self.Atot * pim
        Ad = self.Atot - Am
        fd = np.zeros(n)
        fm = np.zeros(n)
        for k in CAT:
            v = self.struct[k] * self.dem[k]
            sh = np.clip(self.part_imp[k] * (phi_p if k != "X" else 1.0) * fact_imp, 0, 1)
            fd += v * (1 - sh)
            fm += v * sh
        dx = getattr(self, "_postes_dx", None)
        if dx is not None:
            # L2-G2 : la production non marchande varie de dx (coût des postes, achats intermédiaires maintenus) : demande
            # finale (I − Ad)·dx, importations intermédiaires de la branche non marchande inchangées
            fd = fd + (np.eye(n) - Ad) @ dx
            fm = fm - Am @ dx
        x = np.linalg.solve(np.eye(n) - Ad, fd)
        m = Am @ x + fm
        return x, m.sum(), Ad, Am

    def _prix(self, pva_prod, pm):
        """p = (pm Am + pva av + p at... ) (I − Ad)⁻¹ ; impôts sur produits proportionnels au prix de production."""
        n = len(self.P)
        cout = pm @ self.Am0 + pva_prod * self.av
        return np.linalg.solve((np.eye(n) - self.Ad0 - np.diag(self.at)).T, cout)

    # ---------------------------------------------------------------------------------------------------------------
    def simuler(self, annees, ex: Exogenes, iterations=60, amorti=0.5, observe_jusqu_a=None, reprise=None, points=None):
        """Simule les années `annees` (consécutives à partir de B + 1). Lot 0 : `reprise` = état de fin d'une année t0
        (capturé par `points`) ; seules les années > t0 sont alors simulées, les lignes antérieures venant de l'état.
        `points` : dict {année: None} rempli par l'état de fin de chacune de ces années (copie profonde)."""
        B, P, BR = self.B, self.P, self.BR
        self._pf_etat = {}                           # v0.9 : portefeuille de dette par année (cohortes)
        self.soc = None
        if SPEC["societes"] == "compte":
            import m21_societes as M21
            assert not ex.patrimoine_endogene, "compte des sociétés et revenus du patrimoine estimés : double compte"
            self.soc = M21.CompteSocietes(self.B, ex.variante_societes)
            self.soc.initialiser()
        self._Z_hist = {}
        r = {k: e.res.params for k, e in self.eq.items()}
        m, men, apu, em = self.macro, self.men, self.apu, self.emp
        H = {}
        self.H = H                                   # historiques (observés jusqu'à B, simulés ensuite)
        # --- initialisation à partir des observations
        for b in BR:
            h = self.hist[b]
            H[b] = {v: {t: float(h[v][t]) for t in range(B - 3, B + 1)} for v in ("q", "n", "pva", "i", "k")}
            H[b]["cn"] = {t: float(self.hist_cout[b].wb[t] / h.ns[t]) for t in range(B - 3, B + 1)}
        g = self.panel.groupby("annee")[["wb", "ns", "n", "va_cp", "q"]].sum(min_count=1)
        A = {"w": {t: g.wb[t] / g.ns[t] for t in range(B - 3, B + 1)},
             "pva_m": {t: g.va_cp[t] / g.q[t] for t in range(B - 3, B + 1)},
             "prod_m": {t: g.q[t] / g.n[t] for t in range(B - 3, B + 1)},
             "pc": {t: m.p_c[t] for t in range(B - 3, B + 1)},
             "C": {t: m.c[t] for t in range(B - 3, B + 1)},
             "rdb": {t: men.rdb[t] for t in range(B - 3, B + 1)},
             "rdbc": {t: men.rdb[t] for t in range(B - 3, B + 1)},
             "mcu": {t: 1.0 for t in range(B - 3, B + 1)},
             "X": {t: m.x[t] for t in range(B - 3, B + 1)}, "M": {t: m.m[t] for t in range(B - 3, B + 1)},
             "u": {t: m.chomage[t] for t in range(B - 3, B + 1)},
             "px": {t: m.p_x[t] for t in range(B - 3, B + 1)}, "pm_agg": {t: m.p_m[t] for t in range(B - 3, B + 1)},
             "pm_nc": {t: m.p_m[t] for t in range(B - 3, B + 1)},
             "ppib": {t: m.p_pib[t] for t in range(B - 3, B + 1)}, "pib": {t: m.pib[t] for t in range(B - 3, B + 1)},
             "emploi": {t: em.emploi[t] for t in range(B - 3, B + 1)}}
        A["ebe"] = {t: men.ebe[t] for t in range(B - 3, B + 1)}
        self.A_courant = A
        A["d4"] = {t: men.d4[t] for t in range(B - 3, B + 1)}
        # constantes recalées : résidu moyen des 3 dernières années observées (hors 2020-2021)
        self.c_rev = {}
        for poste in ("ebe", "d4"):
            rr = self.eq["revenus_" + poste].res.params
            y, pn = np.log(men[poste]), np.log(m.pib_cp)
            res_ = [(y[t] - y[t - 1]) - (rr["const"] + rr["dpibn"] * (pn[t] - pn[t - 1]) + rr["dpc"] * np.log(m.p_c[t] / m.p_c[t - 1])
                                         + rr["ecm_1"] * (y[t - 1] - pn[t - 1]) + rr["r_1"] * m.taux_long[t - 1])
                    for t in [a for a in range(B - 6, B + 1) if a not in (2020, 2021)][-3:]]
            self.c_rev[poste] = float(np.mean(res_))
        D_ = E.demande_ponderee(m)
        A["D"] = {t: D_[t] for t in range(B - 3, B + 1)}
        # comptes en niveau à l'année de base
        mb, ab = men.loc[B], apu.loc[B]
        pib_n0 = m.pib_cp[B]
        cout_usage0 = None
        # demande finale de base (M€ prix de base de l'année B)
        dem0 = dict(self.tot)
        x_B, M_B, _, _ = self._leontief_base(dem0)
        res = []
        pva_prev = {b: 1.0 for b in BR}
        etat = {"C": dem0["C"], "I_br": {b: H[b]["i"][B] for b in BR}, "X": dem0["X"], "phi": 1.0,
                "w": 1.0, "pva": {b: 1.0 for b in BR}, "n": {b: H[b]["n"][B] for b in BR}}
        idx = {"pva": {b: 1.0 for b in BR}, "w": 1.0, "pc": 1.0, "px": 1.0, "pi": 1.0, "pg": 1.0, "ppib": 1.0}
        niv = {"x": x_B, "rdb": mb.rdb, "dette": ab.dette, "d62": mb.d62, "n_nm": self.n_nm0}
        hist_idx = {B: dict(idx)}
        hist_vol = {B: {"C": dem0["C"], "X": dem0["X"], "I": dem0["I"], "G": dem0["G"], "M": M_B, "q": {b: H[b]["q"][B] for b in BR},
                        "q_nm": self.va_br0["NM"], "n_nm": self.n_nm0, "u": m.chomage[B]}}
        I_autres0 = dem0["I"] - sum(H[b]["i"][B] * (self.T.Fd.loc[self.P, "P51G"].sum() + self.T.Fm.loc[self.P, "P51G"].sum()) / m.fbcf_cp[B] * 0 for b in BR)
        # part de la FBCF des branches marchandes dans la FBCF totale (base) : FBCF des branches en volume chaîné → base
        fbcf_br_B = sum(self.hist[b].i_cp[B] for b in BR)
        conv_I = dem0["I"] / m.fbcf_cp[B]                    # passage comptes nationaux → tableau (prix de base)
        I_autres_B = dem0["I"] - fbcf_br_B * conv_I
        # investissement des ménages (logement, M14 / audit 2026) : endogène, équation du lot 7 sur le revenu disponible
        dl = self.eq["logement"].data
        I_men_B = float(dl.i_cp[B]) * conv_I                      # part ménages de la FBCF « autres » (prix de base)
        A["Imen"] = {t: float(np.exp(dl.iv[t])) for t in range(B - 3, B + 1)}
        rl = r["logement"]
        res_l = [(dl.iv[a] - dl.iv[a - 1]) - (rl["const"] + rl["dlrdb"] * (dl.rdbr[a] - dl.rdbr[a - 1]) + rl["ecart_1"] * (dl.iv[a - 1] - dl.rdbr[a - 1]))
                 for a in [x for x in range(B - 6, B + 1) if x not in (2020, 2021)][-3:]]
        c_log = float(np.mean(res_l))
        fact_imp = np.array([ex.parts_importees.get(p, 1.0) for p in P])
        R = ex.reindustrialisation
        imp_prod0 = self.Am0 @ self.x0 + sum(self.Fm[k] for k in CAT)          # importations par produit, base
        kappa = np.array([(self.hist[b].k[B] / self.hist[b].q[B]) if b in self.hist else 0.0 for b in self.br_prod])
        delta_k = np.array([(1 - (self.hist[b].k[B] - self.hist[b].i[B]) / self.hist[b].k[B - 1]) if b in self.hist else 0.0 for b in self.br_prod])
        va_cap_prec = np.zeros(len(P))
        # Ajustement partiel des prix d'importation répercutés (θ estimé, lot 7) : ln pm_eff_t = ln pm_eff_{t−1} + θ (ln pm_t − ln pm_eff_{t−1}).
        # L'écart initial e_B = ln pm_eff_B − ln pm_B (hausses pas encore répercutées à l'année de base) est reconstitué
        # à partir des prix d'importation observés des 4 années précédant la base.
        theta = self.theta if ex.theta_import is None else ex.theta_import
        e_B = self._ecart_initial(theta)
        lpm_eff = {B: e_B}
        self._ecm_ref, self._ecm_B = {}, {}
        def ecm(cle, val):
            """Terme de rappel ; avec ancrage a : à partir de a + 1, l'écart à l'équilibre constaté en fin d'année a
            (relativement à celui de l'année de base, supposée à l'équilibre) est traité comme durable."""
            a = ex.ancrage
            if a is None:
                return val
            if t == B + 1:
                self._ecm_B[cle] = val
            if t == a + 1:
                self._ecm_ref[cle] = val - self._ecm_B.get(cle, val)
            if t >= a + 1:
                return val - self._ecm_ref.get(cle, 0.0)
            return val
        alt = ex.parametres_alternatifs or {}
        sauv_glob = (E.SIGMA_TRAVAIL, E.PHILLIPS)
        # v0.7 : écart de production (log), initialisé par la loi d'Okun sur le chômage observé
        u_base = lambda a: float(ex.chomage_structurel.get(a, ex.chomage_structurel.iloc[-1] if a > ex.chomage_structurel.index[-1] else ex.chomage_structurel.iloc[0]))  # noqa: E731
        u_star = (lambda a: u_base(a) + self.decalage_ustar(ex, a)) if SPEC["marche_travail"] == "ws" else u_base  # noqa: E731
        self.u_star_courant = u_star
        gap_hist = {a: -OKUN * (float(m.chomage[a]) - u_star(a)) / 100 for a in (B - 1, B)}
        self.gap_hist = gap_hist
        self._hstar_B = float(ex.population_active[B]) * (1 - u_star(B) / 100) - float(self.n_nm0)
        dpot_hist = {}    # écart du log du PIB potentiel à celui de la référence (chocs d'offre cumulés)
        kappa_p = KAPPA_PRIX if ex.kappa_prix is None else ex.kappa_prix   # (nom distinct du ratio capital/production `kappa`)
        mu_imp = MU_IMPORT if ex.mu_import is None else ex.mu_import
        cum_prod = 0.0
        idx_en = np.array([P.index(p_) for p_ in NON_CONCURRENTS if p_ in P])
        idx_ei = np.array([P.index(p_) for p_ in ENERGO_INTENSIFS if p_ in P])
        erel_hist = getattr(self, "_erel_obs", {})
        erel_hist = dict(erel_hist)
        r_central = r
        theta_c = theta
        annees = list(annees)
        if reprise is not None:
            import copy as _copy
            _S = _copy.deepcopy(reprise)
            for _k, _v in _S["self"].items():
                setattr(self, _k, _v)
            _L = _S["locaux"]
            (A, Ad, Am, C, C_cn, D, G_idx, H, IND, I_autres0, I_autres_B, I_br, I_cap, I_cap_br, I_cap_prod,
             I_men_B, I_new, I_tot, Imen, L_, M_B, M_cible, M_cn, Mtot, R, X, X_cn, Z_dem, _, a, a_, a_ferm, alt, b,
             b_, b_pc, base_f, c_log, c_nom, ces_ref, cible_k, clu, clu1, cn, cn_1, conv_I, cout_usage0, croiss_m,
             cum_prod, dC, dIm, dM, dX, defl_nm, delta, delta_k, di, dk_t, dkq, dlpc_1, dlsmic, dlw, dlw_1, dn, dp,
             dpot_hist, e, e_B, e_rel, ecart, emploi, eps_cu, erel_hist, etat, ext, fact_eff, fact_imp, fbcf_br,
             fbcf_br_B, fp, fva, g1, g2, g_b, gap_hist, gap_t, gel, h, hb, hi, hist_idx, hist_vol, i_cap_vol,
             i_men_nom, idx, idx_ei, idx_en, idx_nom, idx_vol, imp_prod0, ind_B, ind_nom, it, k, k_agg, kappa,
             kappa_p, lam_w, lcible1, lcu, lo, loy, lpm_eff, lprel, lprel1, lq, lq1, lq2, lrc1, lsm, ly, m_cu,
             m_cu1, mk, mk_1, mk_t, mu_imp, n_br, n_new, n_nm, n_star, niv, nm, offre, p, p_, pa, part_ind, pc,
             pc_2, pc_idx, pci_b, phi, phi_, pi_idx, pib_n0, pib_vol, pm, pm_agg, pm_brut, pm_nc, pn, poste, pp,
             ppib_est, prev, prod_m, prog, pva, pva_m, pva_new, pva_prev, pva_prod, pw, px, px_idx, q_br, q_new,
             q_nm, q_nm_c, qm, r, rc, rdb, rdb_c, rdbr, rdbr1, re, res, res_, res_l, rev_prim, rho, ri, rl, rm, rp,
             rr, rr0, rr_, rr_1, rr_t, rw, rx, s_l, s_m, sh, surcout_prod, t, tau, tau0, th_, theta, theta_c, tuc_m,
             tucd_b, u_cur, u_new, u_prev, ugap, v, va_cap, va_cap_prec, va_cap_t, va_fut, va_fut_prec, va_prod,
             vam, vm, vm0, vol_m, w, w_, w_idx, w_new, wp_, wpub_t, x, x_B, y, z_ff, z_h) = \
                tuple(_L.get(_n, _ABSENT) for _n in _NOMS_REPRISE)
            annees = [a_ for a_ in annees if a_ > _S["annee"]]
        for t in annees:
            _p_pub = float(SPEC.get("participation_publique") or 0.0)
            if (_p_pub and getattr(ex, "nnm_reference", None) and (t - 1) in ex.nnm_reference and (t - 1) in hist_vol
                    and t in ex.population_active.index):
                # D4 (11 déc. 2026) : participation induite par l'emploi public, séparée de φ. Une variation d'emploi public
                # (et d'emplois directement financés) par rapport à la référence modifie la population active de p fois
                # cette variation, avec un an de retard (panel OCDE EO120 : dLF/dEG 0,35-1,0 ; labo/fiches/D4).
                if not hasattr(ex, "_pa_sans_participation"):
                    ex._pa_sans_participation = ex.population_active.copy()
                # emploi public seul : les emplois de seniors maintenus (emploi_additionnel, m9) ont déjà leur population
                # active dans m9 ; les y inclure serait un double compte
                _d_pub = hist_vol[t - 1]["n_nm"] - float(ex.nnm_reference[t - 1])
                ex.population_active = ex.population_active.copy()
                ex.population_active[t] = float(ex._pa_sans_participation[t]) + _p_pub * _d_pub
            if ex.regime_hook is not None:
                # phase 5 : règle de réaction (régime de politique économique) ; n'utilise que les années < t
                ex.regime_hook(self, ex, t, res)
            if SPEC["salaire_public"] == "instrument":
                # v0.9 : salaire public par tête = indexation sur les prix de l'année précédente × dérive réelle
                # tendancielle (GVT, mesures catégorielles) ; décisions (point d'indice) : niveaux["salaire_public"]
                wp_ = A.setdefault("wpub", {B: 1.0})
                pc_2 = A["pc"][t - 2] if (t - 2) in A["pc"] else float(m.p_c[t - 2])
                wp_[t] = wp_[t - 1] * A["pc"][t - 1] / pc_2 * np.exp(self._preparer_salaire_public()["derive"])
            # paramètres alternatifs (analyse de sensibilité, v0.6) : appliqués à partir de alt["debut"] (2026 par défaut,
            # première année projetée) ; la période observée reste reproduite avec les paramètres centraux et l'ancrage
            # des termes de rappel absorbe les changements de niveau d'équilibre (sinon : dérive artificielle dès 2023).
            if alt and t >= alt.get("debut", 2026):
                r = {k: alt.get("params", {}).get(k, v) for k, v in r_central.items()}
                E.SIGMA_TRAVAIL = alt.get("sigma", sauv_glob[0])
                E.PHILLIPS = alt.get("phillips", sauv_glob[1])
                theta = alt.get("theta", theta_c)
            else:
                r = r_central
                E.SIGMA_TRAVAIL, E.PHILLIPS = sauv_glob
                theta = theta_c
            # valeurs initiales de l'itération : celles de l'année précédente
            prev = hist_vol[t - 1]
            C, X, phi = prev["C"], prev["X"], etat["phi"]
            I_br = {b: H[b]["i"][t - 1] for b in BR}
            q_br = dict(prev["q"])
            n_br = {b: H[b]["n"][t - 1] for b in BR}
            w = A["w"][t - 1]
            pva = {b: H[b]["pva"][t - 1] for b in BR}
            # réindustrialisation : montée en charge progressive, investissement de capacité, surcoût de production
            I_cap, surcout_prod, I_cap_br = 0.0, np.ones(len(P)), {}
            # fermeture d'offre (option) : une part ρ de l'écart de chômage au chômage structurel de l'année précédente
            # est résorbée chaque année par un supplément de demande intérieure (canaux non modélisés : politique
            # monétaire, conditions de crédit, confiance, compétitivité de moyen terme) ; terme intégral (persistant).
            rho = ex.fermeture_offre or 0.0
            if alt and t >= alt.get("debut", 2026) and "rho" in alt:
                rho = alt["rho"]
            z_ff = 0.0
            if rho and ex.lpgf is not None and ex.fermeture_mode == "production":
                # v0.7 : fermeture sur l'écart de production (Y − Y*) ; un choc d'offre (productivité, population active,
                # capital, chômage structurel) déplace Y* et la demande s'ajuste vers le nouveau potentiel. Dans la
                # référence, l'écart vaut −OKUN (u − u*) par construction : les deux fermetures y sont identiques.
                # années de base (≤ B) : même convention que l'ancienne fermeture, pour que la référence calée reste identique
                def _gf(a):
                    if a > B:
                        return gap_hist[a]
                    return -OKUN * (hist_vol[a]["u"] - u_star(a)) / 100
                g1 = _gf(t - 1)
                g2 = _gf(t - 2) if (t - 2) in hist_vol else g1
                # v0.8 : nom distinct de l'argument `amorti` de simuler (amortissement du point fixe) ; en v0.7, ce
                # paramètre écrasait l'amortissement du point fixe (0,5 → 0,3) : défaut corrigé
                a_ferm = _par(ex, "AMORTI_PRODUCTION")
                if alt and t >= alt.get("debut", 2026) and "amorti" in alt:   # v0.8 : variantes à partir d'une date
                    a_ferm = alt["amorti"]
                niv["Z"] = niv.get("Z", 0.0) - (rho * g1 + a_ferm * (g1 - g2))
                # anticipation : ménages et entreprises révisent leur revenu permanent quand le potentiel s'écarte de la
                # référence (part THETA_ANTICIPATION de l'écart de potentiel de l'année précédente, en demande)
                th_ = alt["theta"] if (alt and t >= alt.get("debut", 2026) and "theta" in alt) else _par(ex, "THETA_ANTICIPATION")
                z_ff = th_ * dpot_hist.get(t - 1, 0.0)
            elif rho:
                g1 = hist_vol[t - 1]["u"] - u_star(t - 1)
                g2 = hist_vol[t - 2]["u"] - u_star(t - 2) if (t - 2) in hist_vol else g1
                # correcteur proportionnel-intégral (forme incrémentale) : ρ sur l'écart, AMORTI sur sa variation
                niv["Z"] = niv.get("Z", 0.0) + (rho * g1 + _par(ex, "AMORTI_FERMETURE") * (g1 - g2)) * OKUN / 100
            if alt.get("impulsion_Z"):   # diagnostic (réponse indicielle de la fermeture), sans effet par défaut
                niv["Z"] = niv.get("Z", 0.0) + float(alt["impulsion_Z"].get(t, 0.0))
            Z_dem = (niv.get("Z", 0.0) + z_ff) * (sum(self.va0) + sum(self.tx0))
            if ex.fermeture_ecart is not None and ex.z_reference is not None and t in ex.z_reference:
                # refonte v2 : fermeture en écart à la référence sur l'écart de chômage au chômage structurel endogène ; pas
                # d'anticipation du potentiel (θ) ; la référence n'est pas modifiée (sa trajectoire Z est reprise telle quelle)
                g1 = (hist_vol[t - 1]["u"] - u_star(t - 1)) - (float(ex.u_reference[t - 1]) - float(ex.ustar_reference[t - 1]))
                _phi_pub = 1.0 if SPEC["fermeture_perimetre"] == "marchand" else float(SPEC.get("fermeture_part_publique") or 0.0)
                if _phi_pub and getattr(ex, "nnm_reference", None) and (t - 1) in ex.nnm_reference:
                    # consolidation D (11 déc. 2026) : la fermeture ne corrige pas la baisse du chômage due aux emplois publics
                    # et aux emplois directement financés (emploi_additionnel) : elle ne porte que sur l'emploi marchand
                    d_pub = (hist_vol[t - 1]["n_nm"] - float(ex.nnm_reference[t - 1])
                             + (0.0 if SPEC.get("emploi_public_strict") else self._extra(ex, "emploi_additionnel", t - 1)))
                    g1 += _phi_pub * 100 * d_pub / float(ex.population_active[t - 1])   # D2-C : part φ (scénarios)
                niv["Zdev"] = niv.get("Zdev", 0.0) + ex.fermeture_ecart * g1 * OKUN / 100
                if SPEC["fermeture_variantes"] == "aucune":     # chantier Z1 : Z gelé à la référence
                    niv["Zdev"] = 0.0
                elif SPEC["fermeture_variantes"] == "bornee":   # chantier Z1 : état intégral borné (% du PIB de t − 1)
                    _bz = float(SPEC["fermeture_borne"]) / 100 * float(A["pib"].get(t - 1, m.pib[B])) / (sum(self.va0) + sum(self.tx0))
                    niv["Zdev"] = float(np.clip(niv["Zdev"], -_bz, _bz))
                Z_dem = float(ex.z_reference[t]) + niv["Zdev"] * (sum(self.va0) + sum(self.tx0))
            gel = getattr(ex, "gel", None) or {}
            if "Z" in gel:                                    # v0.9 (phase 4.1) : boucle de fermeture gelée
                Z_dem = gel["Z"][t]
            self._Z_hist[t] = Z_dem
            # lot 2 : part de la fermeture en écart à la référence (volume, unités du tableau entrées-sorties)
            z_dev = (Z_dem - float(ex.z_reference[t])) if (SPEC["fermeture_comptable"] and ex.fermeture_ecart is not None
                                                            and ex.z_reference is not None and t in ex.z_reference) else 0.0
            if SPEC["fermeture_comptable"] == "secteurs_total" and t > FIN_OBS_COMPTES:
                # D7 (13 déc. 2026) : TOUTE la demande de fermeture (référence comprise) est attribuée aux secteurs
                # (60 % consommation des ménages, 40 % FBCF des sociétés), pour que la somme des capacités de financement
                # égale le solde extérieur dans la référence comme dans les variantes. Années observées exclues (calées).
                z_dev = Z_dem
            # D8 : consommation de fermeture en volume des comptes, pour l'assiette des impôts sur les produits (_finances)
            A.setdefault("c_z_vol", {})[t] = ((1 - SPEC["fermeture_part_investissement"]) * z_dev * m.c[B] / dem0["C"]
                                              if SPEC.get("routage_flux") and not SPEC.get("fermeture_sans_fiscalite") else 0.0)
            z_ext = z_dev if SPEC["fermeture_comptable"] == "exterieur" else 0.0
            z_dev = 0.0 if z_ext else z_dev                    # "secteurs" : z_dev ; "exterieur" : z_ext
            # chantier A (L2-02) : écart d'offre non réalisé (données de t − 1), pour l'investissement et la consommation
            g_inv = g_con = 0.0
            if SPEC["investissement_cible"] == "anticipee" or SPEC["conso_revenu"] == "permanent":
                gs_A, s_A = self._ecart_offre(ex, t, cum_prod, u_star, hist_vol)
                if SPEC["investissement_cible"] == "anticipee":
                    g_inv = _par(ex, "THETA_K_ANTICIPATION") * gs_A
                if SPEC["conso_revenu"] == "permanent":
                    g_con = _par(ex, "THETA_C_PERMANENT") * gs_A
            if R:
                # délai de construction (audit 2026) : les capacités sont financées et construites pendant `delai` ans
                # (2 ans par défaut) avant de produire ; la substitution aux importations suit les capacités en service.
                L_ = int(R.get("delai", DELAI_CAPACITES))
                prog_f = lambda a: min(1.0, max(0.0, (a - R["debut"] + 1 - L_) / R.get("duree", 5)))  # noqa: E731
                prog = prog_f(t)
                fact_imp = np.array([1 - (1 - R["produits"].get(p, 1.0)) * prog for p in P])
                croiss_m = hist_vol[t - 1]["M"] / M_B
                va_cap = (1 - fact_imp) * imp_prod0 * croiss_m * self.av      # VA des capacités en service (prix de base)
                # capacités en construction : investissement réparti sur le délai, en avance sur la production
                va_fut = (1 - np.array([1 - (1 - R["produits"].get(p, 1.0)) * prog_f(t + L_) for p in P])) * imp_prod0 * croiss_m * self.av
                va_fut_prec = (1 - np.array([1 - (1 - R["produits"].get(p, 1.0)) * prog_f(t - 1 + L_) for p in P])) * imp_prod0 * croiss_m * self.av
                I_cap_prod = kappa * np.maximum(va_fut - va_fut_prec, 0) + delta_k * kappa * va_cap_prec
                I_cap = float(I_cap_prod.sum())
                I_cap_br = {b: float(I_cap_prod[self.br_prod == b].sum()) for b in BR}
                surcout_prod = 1 + R.get("surcout", 0.0) * np.divide(va_cap, self.va0, out=np.zeros(len(P)), where=self.va0 > 0)
                va_cap_t = va_cap
            for it in range(iterations):
                # ---- 1. prix
                pm_brut = np.array([float(ex.prix_import.loc[t, p]) if p in ex.prix_import.columns else 1.0 for p in P])
                lpm_eff[t] = lpm_eff[t - 1] + theta * (np.log(pm_brut) - lpm_eff[t - 1])
                pm = np.exp(lpm_eff[t] - e_B)
                # v0.7 : délocalisation des productions énergo-intensives quand l'énergie importée renchérit (prix relatif,
                # écart à 2025 ; nul dans la référence où tous les prix d'importation suivent l'inflation de la zone euro)
                e_rel = float(pm[idx_en].mean() / (pm * self.poids_pm_nc).sum() * self.poids_pm_nc.sum())
                erel_hist[t] = e_rel
                fact_eff = fact_imp.copy()
                if t > 2025 and 2025 in erel_hist and _par(ex, "ELAST_DELOC_ENERGIE"):
                    fact_eff[idx_ei] = fact_eff[idx_ei] * (e_rel / erel_hist[2025]) ** _par(ex, "ELAST_DELOC_ENERGIE")
                w_idx = w / A["w"][B]
                if SPEC["salaire_public"] == "instrument":
                    # v0.9 : O, P, Q valorisés au coût salarial public ; L (loyers) indexés sur les prix de l'année précédente
                    # V7-PA-05 (variante) : loyers indexés sur les prix de l'année précédente (central) ou sur le salaire
                    # par tête de l'année précédente (SPEC["loyers"] = "salaires", loyers de marché)
                    loy = (A["w"][t - 1] / A["w"][B]) if SPEC.get("loyers", "prix_decale") == "salaires" else A["pc"][t - 1] / A["pc"][B]
                    wpub_t = A["wpub"][t] * (1 + _niv(ex, "salaire_public", t))      # V7-D06 : point d'indice compris
                    pva_prod = np.array([pva[b] / H[b]["pva"][B] if b in pva else (loy if p_.startswith("CPA_L") else wpub_t)
                                         for b, p_ in zip(self.br_prod, self.P)]) * surcout_prod
                else:
                    pva_prod = np.array([pva[b] / H[b]["pva"][B] if b in pva else w_idx for b in self.br_prod]) * surcout_prod
                pp = self._prix(pva_prod, pm)
                if SPEC["prix_va"] == "ci_hausse":
                    pci_b = self._prix_ci_branches(pp, pm)
                    A.setdefault("pci", {b: {B: 1.0} for b in BR})
                    for b in BR:
                        A["pci"][b][t] = pci_b[b]
                def pfin(k):
                    v = self.struct[k] * self.tot[k]
                    sh = self.part_imp[k] * phi
                    return float(((v * (1 - sh) * pp).sum() + (v * sh * pm).sum()) / v.sum())
                pc_idx, px_idx, pi_idx = pfin("C"), pfin("X"), pfin("I")
                A.setdefault("pi_idx", {B: 1.0})[t] = pi_idx
                pc = m.p_c[B] * pc_idx * float(np.exp(_niv(ex, "prix_conso", t)))
                px = m.p_x[B] * px_idx
                pm_agg = m.p_m[B] * float((pm * (self.Am0 @ self.x0 + sum(self.Fm[k] for k in CAT))).sum() / (self.Am0 @ self.x0 + sum(self.Fm[k] for k in CAT)).sum())
                pm_nc = m.p_m[B] * float((pm * self.poids_pm_nc).sum())
                # ---- 2. salaires (secteur marchand, par tête)
                qm = sum(q_br.values()); nm = sum(n_br.values())
                prod_m = qm / nm
                vam = sum(q_br[b] * pva[b] for b in BR)
                pva_m = vam / qm
                u_prev = hist_vol[t - 1]["u"]
                rw = r["salaires"]
                ugap = u_prev - float(ex.chomage_structurel.get(t, ex.chomage_structurel.iloc[-1]))
                # phase 4.2 : cible de long terme en prix de VA (v0.9) ou en prix à la consommation (M19) ; SMIC endogène
                if SPEC["salaires"] in ("cible_conso", "cible_conso_smic"):
                    lam_w, lcible1 = rw["ecm_c_1"], np.log(A["pc"][t - 1])
                else:
                    lam_w, lcible1 = rw["ecm_1"], np.log(A["pva_m"][t - 1])
                b_pc = rw["dlpc"] if SPEC["indexation_salaires"] is None else SPEC["indexation_salaires"]
                dlsmic = 0.0
                if "dlsmic" in rw:
                    lsm = A.setdefault("lsmic", {a_: float(self._w_donnees.lsmic[a_]) for a_ in range(B - 2, B + 1)})
                    dlw_1 = np.log(A["w"][t - 1] / A["w"][t - 2])
                    dlpc_1 = np.log(A["pc"][t - 1] / A["pc"][t - 2]) if (t - 2) in A["pc"] else float(np.log(m.p_c[t - 1] / m.p_c[t - 2]))
                    lsm[t] = lsm[t - 1] + np.log(pc / A["pc"][t - 1]) + 0.5 * max(dlw_1 - dlpc_1, 0.0) + _niv(ex, "coup_de_pouce_smic", t)
                    dlsmic = lsm[t] - lsm[t - 1]
                dlw = (rw["const"] + b_pc * np.log(pc / A["pc"][t - 1]) + rw["dlprod"] * np.log(prod_m / A["prod_m"][t - 1])
                       + rw.get("dlsmic", 0.0) * dlsmic
                       + SPEC["indexation_retard"] * (np.log(A["pc"][t - 1] / A["pc"][t - 2]) if (t - 2) in A["pc"] else float(np.log(m.p_c[t - 1] / m.p_c[t - 2])))
                       + E.PHILLIPS * ugap * (_par(ex, "ASYM_SALAIRES") if ugap > 0 else 1.0))
                dlw = dlw + ecm("w", lam_w * (np.log(A["w"][t - 1]) - lcible1 - np.log(A["prod_m"][t - 1])
                                              - _niv(ex, "ancre_salaire", t) - self._deplacement_ws(ex, t)))
                # v0.8 : "ancre_salaire" (log) déplace la cible de long terme du coût salarial par tête : incidence de long
                # terme des prélèvements sur les entreprises (part supportée par les salariés), document 19
                if ex.choc_salaire is not None:
                    dlw += float(ex.choc_salaire.get(t, 0.0))
                dlw += _cal(ex, "salaire", t)
                if SPEC["mecanismes"]:
                    dlw = _crochet("dlw", dlw, locals())
                w_new = A["w"][t - 1] * np.exp(dlw)
                if "prix_salaires" in gel:
                    w_new = gel["prix_salaires"]["w"][t]
                # ---- 3. prix de la valeur ajoutée et emploi par branche
                re, rp, ri = r["emploi"], r["prix_va"], r["investissement"]
                pva_new, n_new, I_new = {}, {}, {}
                m_cu1 = A["mcu"].get(t - 1, 1.0)     # multiplicateur du coût d'usage appliqué l'année précédente
                # v0.7 : approfondissement du capital (cohérence avec le PIB potentiel Cobb-Douglas). Quand le capital croît
                # plus vite que la production par rapport à la référence, la cible d'emploi de long terme baisse de
                # α/(1−α) × (dk − dq) ; nul dans la référence.
                if SPEC["cible_k"] and ex.lk_ref is not None and t in ex.lk_ref.index and (t - 1) in ex.ly_ref.index and (t - 1) in A["pib"]:
                    # lk_ref[t] = capital de fin d'année t − 1 (colonne capital_marchand de l'année t)
                    dkq = (np.log(sum(H[b_]["k"][t - 1] for b_ in BR)) - float(ex.lk_ref[t])) - (np.log(A["pib"][t - 1]) - float(ex.ly_ref[t - 1]))
                    cible_k = _par(ex, "ALPHA_K") / (1 - _par(ex, "ALPHA_K")) * dkq
                else:
                    cible_k = 0.0
                for b in BR:
                    hb = H[b]
                    cn = hb["cn"][B] * w_new / A["w"][B] * self._coin_cout(ex, t)
                    cn_1 = hb["cn"][t - 1]
                    eff = lambda rr: rr.get("const", 0) + rr.get(f"fe_{b}", 0) + rr.get(f"tr_{b}", 0) * (t - 2010)  # noqa: E731
                    lq, lq1, lq2 = np.log(q_br[b]), np.log(hb["q"][t - 1]), np.log(hb["q"][t - 2])
                    # emploi
                    lrc1 = np.log(cn_1) - np.log(hb["pva"][t - 1])
                    g_b = self.g_prod[b] + (0.0 if ex.productivite is None else float(ex.productivite.get(t, 0.0)))
                    # chantier A : choc d'efficience du travail → (1 − σ) à coût réel donné (le coût réel porte σ)
                    f_e = (1 - E.SIGMA_TRAVAIL) if SPEC["choc_productivite"] == "efficience" else 1.0
                    dn = (self.c_emp[b] + re["dlq"] * (lq - lq1) + re["dlq_1"] * (lq1 - lq2) + re["dlh_1"] * (np.log(hb["n"][t - 1]) - np.log(hb["n"][t - 2]))
                          + ecm(("n", b), re["ecm_1"] * (np.log(hb["n"][t - 1]) - lq1 + E.SIGMA_TRAVAIL * lrc1 + self.g_prod[b] * (t - 1 - B) + f_e * cum_prod + cible_k))  # v0.7 : choc de productivité cumulé dans la cible de long terme (auparavant effacé par la correction d'erreur)
                          - f_e * (g_b - self.g_prod[b]) + _cal(ex, "emploi", t) * _part_calage_emploi(ex, b, t))
                    if SPEC["mecanismes"]:
                        dn = _crochet("dn", dn, locals())
                    n_new[b] = hb["n"][t - 1] * np.exp(dn)
                    if "emploi" in gel:
                        n_new[b] = gel["emploi"][b][t]
                    # prix de la VA
                    clu = cn * n_new[b] / q_br[b]
                    clu1 = cn_1 * hb["n"][t - 1] / hb["q"][t - 1]
                    tucd_b = self._tuc(b, t, q_br[b], H) - self.tuc_moy[S.TUC_BRANCHE[b]] if b in S.TUC_BRANCHE else 0.0
                    mk = (ex.marges_branche or {}).get(b, {})
                    mk_t, mk_1 = float(mk.get(t, 0.0)), float(mk.get(t - 1, 0.0))
                    z_h = 0.0
                    if "z_ci_h" in rp:   # phase 4.2 : hausses des coûts intermédiaires × levier CI/VA de base
                        z_h = self._levier_ci[b] * max(np.log(A["pci"][b][t] / A["pci"][b][t - 1]), 0.0)
                    if SPEC["tension_prix"] == "aucune":
                        tucd_b = 0.0      # phase 4.2 : effet de tension non significatif (0,001 ± 0,001), source de dérive
                    dp = (self.c_prix[b] + rp["dlclu"] * np.log(clu / clu1) + rp["dlq"] * (lq - lq1) + rp.get("tucd", 0.0) * tucd_b
                          + rp.get("z_ci_h", 0.0) * z_h
                          + ecm(("p", b), (rp["ecm_f"] * (np.log(hb["pva"][t - 1]) - self._theta_b[b] * np.log(clu1)
                                                          - (1 - self._theta_b[b]) * self._lck(b, t - 1, A, H) - mk_1) if "ecm_f" in rp
                                           else rp["ecm_1"] * (np.log(hb["pva"][t - 1]) - np.log(clu1) - mk_1))) + _cal(ex, "prix", t)
                          + mk_t - mk_1 + (0.0 if b in S.TUC_BRANCHE else kappa_p * gap_hist[t - 1]))
                    if SPEC["mecanismes"]:
                        dp = _crochet("dp", dp, locals())
                    pva_new[b] = hb["pva"][t - 1] * np.exp(dp)
                    if "prix_salaires" in gel:
                        pva_new[b] = gel["prix_salaires"]["pva"][b][t]
                    # investissement (accélérateur) + coût d'usage
                    di = (self.c_inv[b] + ri["dlq"] * (lq - lq1) + ri["dlq_1"] * (lq1 - lq2)
                          + ri["li_1"] * np.log(hb["i"][t - 1] / m_cu1) + ri["lk_1"] * np.log(hb["k"][t - 1])
                          + ri["lq_1"] * ((lq1 + g_inv) if g_inv else lq1)      # chantier A : production anticipée
                          + _cal(ex, "investissement", t))
                    # v0.6 : la dynamique de branche porte sur l'investissement hors effet du coût d'usage ; l'effet du coût
                    # d'usage est appliqué en niveau (en v0.5 il était réappliqué chaque année et se cumulait : effet de long
                    # terme d'une baisse d'IS environ 3,5 fois l'élasticité estimée)
                    if SPEC["mecanismes"]:
                        di = _crochet("di", di, locals())
                    I_new[b] = hb["i"][t - 1] / m_cu1 * np.exp(di)
                # effet du coût d'usage (IS, taux) : élasticité de long terme agrégée, ajustement à la vitesse des branches
                tau = float(ex.taux_is.get(t, ex.taux_is.iloc[-1])); tau0 = float(ex.taux_is.get(B, tau))
                rr_ = _taux_prive(ex, "taux_prive_entreprises", t); rr0 = float(ex.taux_long.get(B, rr_))
                lcu = np.log((max(rr_, -5) / 100 + E.DELTA_USAGE) / (1 - tau / 100)) - np.log((max(rr0, -5) / 100 + E.DELTA_USAGE) / (1 - tau0 / 100))
                if SPEC["mecanismes"]:
                    lcu = _crochet("lcu", lcu, locals())
                eps_cu = self.eq["investissement_snf"].lr["long terme : élasticité au coût d'usage du capital"]
                if alt and t >= alt.get("debut", 2026) and "investissement_snf" in alt.get("params", {}):
                    pa = alt["params"]["investissement_snf"]
                    eps_cu = -float(pa["lcu_1"]) / float(pa["ecm_1"])
                # convergence progressive vers l'effet de long terme ε·Δln(coût d'usage), à la vitesse de rappel des branches
                # (v0.6 ; en v0.5 la vitesse était comptée depuis l'année de base, d'où un effet presque immédiat en 2028)
                m_cu = float(np.exp(np.log(m_cu1) + (-ri["li_1"]) * (eps_cu * lcu - np.log(m_cu1))))
                I_new = {b: v * m_cu for b, v in I_new.items()}
                # PIB nominal (indice, base B) : VA marchande en valeur + VA non marchande (volume × salaire)
                q_nm_c = hist_vol[t - 1]["q_nm"] if it == 0 else q_nm
                vm = sum(q_br[b] / H[b]["q"][B] * self.hist[b].va_cp[B] * pva_new[b] / H[b]["pva"][B] for b in BR)
                fva = self._facteur_va_seniors(ex, t, A)
                vm *= fva
                vm0 = sum(self.hist[b].va_cp[B] for b in BR)
                s_m = sum(self.va_br0[b] for b in BR) / sum(self.va_br0.values())
                if SPEC["salaire_public"] == "instrument":
                    s_l = float(self.va0[np.array([p_.startswith("CPA_L") for p_ in self.P])].sum()) / self.va_br0["NM"]
                    defl_nm = s_l * ((A["w"][t - 1] / A["w"][B]) if SPEC.get("loyers", "prix_decale") == "salaires" else A["pc"][t - 1] / A["pc"][B]) + (1 - s_l) * A["wpub"][t] * (1 + _niv(ex, "salaire_public", t))
                else:
                    defl_nm = w_new / A["w"][B]
                idx_nom = s_m * vm / vm0 + (1 - s_m) * (q_nm_c / self.va_br0["NM"]) * defl_nm
                vol_m = sum(q_br[b] for b in BR) / sum(H[b]["q"][B] for b in BR) * fva
                idx_vol = s_m * vol_m + (1 - s_m) * q_nm_c / self.va_br0["NM"]
                A["pib_nom_idx"] = A.get("pib_nom_idx", {B: 1.0})
                idx_nom *= float(np.exp(_cal(ex, "pib_nominal", t)))
                A["pib_nom_idx"][t] = idx_nom
                ppib_est = m.p_pib[B] * idx_nom / idx_vol
                # ---- 4. demande finale
                rc = r["consommation"]
                rdb = self._rdb(t, w_new, n_new, niv, hist_vol, A, ex, pc, mb)
                rdb_c = rdb + self._conso_effectif(ex, t)          # hétérogénéité des propensions (M14)
                rdbr, rdbr1 = rdb_c / pc, A["rdbc"][t - 1] / A["pc"][t - 1]
                u_cur = prev["u"] if it == 0 else u_cur
                # v0.7 : épargne de précaution (variation du chômage) et taux d'intérêt réel (variation)
                rr_t = _taux_prive(ex, "taux_prive_menages", t) - 100 * np.log(A["pc"][t - 1] / A["pc"][t - 2]) if (t - 2) in A["pc"] else 0.0
                rr_1 = _taux_prive(ex, "taux_prive_menages", t - 1, ex.taux_long.iloc[0]) - 100 * np.log(A["pc"][t - 2] / A["pc"][t - 3]) if (t - 3) in A["pc"] else rr_t
                dC = (rc["const"] + rc["dlrdb"] * np.log(rdbr / rdbr1) + rc.get("du", 0.0) * (u_cur - prev["u"]) + ecm("c", rc["ecart_1"] * (np.log(A["C"][t - 1]) - np.log(rdbr1) - g_con)) + _cal(ex, "c", t)
                      - _par(ex, "PSI_CHOMAGE") / 100 * (u_cur - prev["u"]) - _par(ex, "PSI_TAUX") / 100 * (rr_t - rr_1))
                if SPEC["mecanismes"]:
                    dC = _crochet("dC", dC, locals())
                C_cn = A["C"][t - 1] * np.exp(dC)
                if "C" in gel:
                    C_cn = gel["C"][t]
                rx = r["exportations"]
                pw = float(ex.prix_mondial[t]) / float(ex.prix_mondial[t - 1])
                dX = rx["const"] + rx["dldm"] * np.log(float(ex.demande_mondiale[t]) / float(ex.demande_mondiale[t - 1])) + rx["dlprel"] * (np.log(px / A["px"][t - 1]) - np.log(pw)) + _cal(ex, "x", t)
                if SPEC["mecanismes"]:
                    dX = _crochet("dX", dX, locals())
                X_cn = A["X"][t - 1] * np.exp(dX)
                G_idx = float(ex.conso_publique[t]) / float(ex.conso_publique[B])
                fbcf_br = sum(I_new[b] / self.hist[b].i[B] * self.hist[b].i_cp[B] for b in BR) * conv_I
                dIm = (rl["const"] + c_log + rl["dlrdb"] * np.log(rdbr / rdbr1)
                       + ecm("log", rl["ecart_1"] * (np.log(A["Imen"][t - 1]) - np.log(rdbr1))) + _cal(ex, "logement", t))
                if SPEC["mecanismes"]:                                   # consolidation C (C4) : taux réel et logement
                    dIm = _crochet("dIm", dIm, locals())
                Imen = A["Imen"][t - 1] * np.exp(dIm)
                # FBCF « autres » (APU, ISBLSM, ménages) : l'indice exogène s'applique au total de l'année de base, de sorte que
                # les mesures (investissement public, logements sociaux) gardent leur montant ; la part des ménages est
                # remplacée par sa valeur endogène.
                # v0.6 (contre-expertise) : `autres_investissements` exclut désormais l'investissement des ménages (endogène).
                # En v0.5, l'indice observé incluait le logement des ménages, compté une seconde fois par l'équation de
                # logement dans les rétrosimulations (double compte de la dynamique du logement).
                I_tot = (fbcf_br + (I_autres_B - I_men_B) * float(ex.autres_investissements[t]) / float(ex.autres_investissements[B])
                         + I_men_B * Imen / A["Imen"][B] + I_cap
                         + _par(ex, "THETA_TRESORERIE") * self._profits(ex, t)["conserve"] / pi_idx)
                self._postes_dx = self._postes_publics(ex, t) if SPEC.get("postes_publics") else None
                _pz = SPEC["fermeture_part_investissement"] if SPEC.get("fermeture_vecteur_coherent") else 0.4
                self.dem = {"C": dem0["C"] * C_cn / m.c[B] + (1 - _pz) * (Z_dem - z_ext), "G": dem0["G"] * G_idx, "I": I_tot + _pz * (Z_dem - z_ext), "S": dem0["S"] + _cal(ex, "stocks", t) * sum(self.va0),
                            "X": dem0["X"] * X_cn / m.x[B] + z_ext}
                # ---- 5. importations (équation agrégée) et production
                rm = r["importations"]
                D = sum(w_ * v for w_, v in zip(E.CONTENU_IMPORT.values(), (self.dem["C"] / dem0["C"] * m.c[B], self.dem["G"] / dem0["G"] * m.g[B],
                                                                            (self.dem["I"] + self.dem["S"]) / (dem0["I"] + dem0["S"]) * m.fbc[B], (X_cn + z_ext * m.x[B] / dem0["X"]) if z_ext else X_cn)))
                lprel, lprel1 = np.log(pm_nc / ppib_est), np.log(A["pm_nc"][t - 1] / A["ppib"][t - 1])
                dM = (rm["const"] + rm["dld"] * np.log(D / A["D"][t - 1]) + rm["dlprel"] * (lprel - lprel1)
                      + ecm("m", rm["lm_1"] * np.log(A["M"][t - 1]) + rm["ld_1"] * np.log(A["D"][t - 1]) + rm["lprel_1"] * lprel1)
                      + rm["t"] * (t - 2010) + _cal(ex, "m", t) + mu_imp * (gap_hist[t - 1] - gap_hist.get(t - 2, gap_hist[t - 1])))
                if SPEC["mecanismes"]:
                    dM = _crochet("dM", dM, locals())
                M_cn = A["M"][t - 1] * np.exp(dM)
                M_cible = M_B * M_cn / m.m[B]
                lo, hi = 0.3, SPEC["phi_borne_haute"]
                for _ in range(40):
                    phi_ = 0.5 * (lo + hi)
                    x, Mtot, Ad, Am = self._leontief(phi_, fact_eff)
                    if Mtot > M_cible:
                        hi = phi_
                    else:
                        lo = phi_
                if ex.phi_impose is not None:
                    # variante de réindustrialisation : comportement d'importation des autres produits inchangé (facteur
                    # commun repris du compte central), parts importées des produits ciblés réduites
                    phi_ = float(ex.phi_impose[t])
                    x, Mtot, Ad, Am = self._leontief(phi_, fact_eff)
                    M_cn = m.m[B] * Mtot / M_B
                va_prod = self.av * x
                q_new = {b: H[b]["q"][B] * va_prod[self.br_prod == b].sum() / self.va_br0[b] for b in BR}
                q_nm = va_prod[self.br_prod == "NM"].sum()
                if SPEC["non_marchand"] == "branches":
                    n_nm = sum(v["n0"] * va_prod[v["idx"]].sum() / v["va0"] * np.exp(-v["g"] * (t - B)) for v in self._preparer_nm().values())
                else:
                    n_nm = self.n_nm0 * q_nm / self.va_br0["NM"]
                niv["n_nm"] = n_nm
                emploi = sum(n_new.values()) + n_nm + self._extra(ex, "emploi_additionnel", t)
                u_new = 100 * (1 - emploi / float(ex.population_active[t]))
                # ---- amortissement et convergence
                ecart = abs(np.log(sum(q_new.values()) / sum(q_br.values()))) + abs(np.log(w_new / w)) + abs(u_new - u_cur) / 100
                q_br = {b: q_br[b] ** (1 - amorti) * q_new[b] ** amorti for b in BR}
                n_br, pva, w, phi, u_cur = n_new, pva_new, w_new, phi_, u_new
                if ecart < 1e-7 and it > 2:
                    break
            if R:
                va_cap_prec = va_cap_t
            # ---- enregistrement de l'année t
            for b in BR:
                hb = H[b]
                hb["q"][t], hb["n"][t], hb["pva"][t], hb["i"][t] = q_br[b], n_br[b], pva[b], I_new[b]
                hb["cn"][t] = hb["cn"][B] * w / A["w"][B] * self._coin_cout(ex, t)
                delta = 1 - (self.hist[b].k[B] - self.hist[b].i[B]) / self.hist[b].k[B - 1]
                # capital : investissement de la branche + investissement de capacité (réindustrialisation), converti
                # des prix de base du tableau en volume des comptes de branche au prorata de la FBCF de base
                i_cap_vol = I_cap_br.get(b, 0.0) * self.hist[b].i[B] / max(self.hist[b].i_cp[B] * conv_I, 1e-9)
                # lot 2 (fermeture comptable) : part investissement de Zdev répartie au prorata de la FBCF des branches
                i_z = (SPEC["fermeture_part_investissement"] * z_dev / conv_I * (I_new[b] / self.hist[b].i[B] * self.hist[b].i_cp[B] * conv_I) / max(fbcf_br, 1e-9)
                       * self.hist[b].i[B] / max(self.hist[b].i_cp[B], 1e-9)) if z_dev else 0.0
                # D8 : « fermeture_capital » False = la part FBCF de Z est comptée dans la FBCF des sociétés (comptes) sans
                # créer de capital productif (évite la boucle Z → capital → potentiel → Z)
                hb["k"][t] = hb["k"][t - 1] * (1 - delta) + I_new[b] + i_cap_vol + (i_z if SPEC["fermeture_capital"] else 0.0)
            A["w"][t], A["pva_m"][t], A["prod_m"][t], A["pc"][t] = w, pva_m, prod_m, pc
            A["C"][t], A["rdb"][t], A["X"][t], A["M"][t], A["u"][t] = C_cn, rdb, X_cn, M_cn, u_cur
            A["rdbc"][t] = rdb_c
            A["mcu"][t] = m_cu
            A["Imen"][t] = Imen
            A["px"][t], A["pm_agg"][t], A["D"][t], A["ppib"][t] = px, pm_agg, D, ppib_est
            A["pm_nc"][t] = pm_nc
            A["ebe"][t], A["d4"][t] = self._revenus_patrimoine(t, A, ex, pc)
            if SPEC["mecanismes"]:
                _crochet("fin_annee", None, locals())
            pib_vol = (sum(q_br.values()) / sum(H[b]["q"][B] for b in BR) * self._facteur_va_seniors(ex, t, A)
                       * sum(self.va_br0[b] for b in BR) + q_nm) / sum(self.va_br0.values())
            A["pib"][t] = m.pib[B] * pib_vol
            A["emploi"][t] = emploi
            # ---- v0.7 : production potentielle et écart de production de l'année t
            k_agg = sum(H[b]["k"][t - 1] for b in BR)
            n_star = float(ex.population_active[t]) * (1 - u_star(t) / 100)
            cum_prod += 0.0 if ex.productivite is None else float(ex.productivite.get(t, 0.0))
            ly = float(np.log(A["pib"][t]))
            if SPEC["potentiel"] == "ces_marchand":
                if SPEC["choc_productivite"] == "efficience":   # chantier A : efficience du travail marchand
                    base_f = self.ln_potentiel_ces(t, k_agg, n_star, q_nm, n_nm, choc_e=cum_prod)
                else:
                    base_f = self.ln_potentiel_ces(t, k_agg, n_star, q_nm, n_nm) + cum_prod
            else:
                base_f = ALPHA_K * np.log(k_agg) + (1 - ALPHA_K) * np.log(n_star) + (
                    (1 - ALPHA_K) * cum_prod if SPEC["choc_productivite"] == "efficience" else cum_prod)
            if ex.lpgf is not None and t in ex.lpgf.index:
                gap_t = ly - (float(ex.lpgf[t]) + base_f)
            else:
                gap_t = -OKUN * (u_cur - u_star(t)) / 100
            gap_hist[t] = gap_t
            ces_ref = getattr(ex, "ces_ref", None)
            if SPEC["potentiel"] == "ces_marchand" and ces_ref is not None and t in ces_ref["lk"].index:
                # v0.9 (backtest) : potentiel attendu = même CES avec capital et emploi structurel de référence
                dpot_hist[t] = base_f - self.ln_potentiel_ces(t, float(np.exp(ces_ref["lk"][t])), float(ces_ref["nstar"][t]), q_nm, n_nm)
            elif ex.lpot_ref is not None and t in ex.lpot_ref.index:
                dpot_hist[t] = (ly - gap_t) - float(ex.lpot_ref[t])
                # v0.8 : part de l'écart de potentiel due au capital (endogène à la demande) prise en compte dans
                # l'anticipation (PART_K_ANTICIPATION = 1 : comme en v0.7 ; 0 : seuls les chocs exogènes d'offre)
                if ex.lk_ref is not None and t in ex.lk_ref.index:
                    dk_t = np.log(k_agg) - float(ex.lk_ref[t])
                    dpot_hist[t] -= (1 - _par(ex, "PART_K_ANTICIPATION")) * ALPHA_K * dk_t
            offre = dict(ecart_production=100 * gap_t, pib_potentiel=float(np.exp(ly - gap_t)), lpgf_implicite=ly - gap_t - base_f,
                         emploi_structurel=n_star, capital_marchand=k_agg, emploi_non_marchand=n_nm,
                         salaire_public_idx=float(A["wpub"][t]) if "wpub" in A else float(w / A["w"][B]))
            hist_vol[t] = {"C": self.dem["C"], "X": self.dem["X"], "I": self.dem["I"], "G": self.dem["G"], "M": Mtot,
                           "q": dict(q_br), "q_nm": q_nm, "n_nm": n_nm, "u": u_cur}
            etat["phi"] = phi
            # FBCF des branches marchandes en valeur, rapportée à la base (compte des sociétés)
            A.setdefault("fbcf_ent_ratio", {})[t] = (fbcf_br + SPEC["fermeture_part_investissement"] * z_dev) * pi_idx / (fbcf_br_B * conv_I)
            fp = self._finances(t, A, niv, mb, ab, ex, w, n_br, n_nm, pc, pib_vol, q_br, pva)
            tuc_m = sum(self._tuc(b, t, q_br[b], H) * H[b]["q"][B] for b in S.TUC_BRANCHE) / sum(H[b]["q"][B] for b in S.TUC_BRANCHE)
            IND = [b for b in BR if b.startswith("C")]
            ind_nom = sum(q_br[b] / H[b]["q"][B] * self.hist[b].va_cp[B] * pva[b] / H[b]["pva"][B] for b in IND)
            ind_B = sum(self.hist[b].va_cp[B] for b in IND)
            part_ind = 100 * ind_B / m.pib_cp[B] * (ind_nom / ind_B) / A["pib_nom_idx"][t]
            # comptes d'agents (audit 2026) : RNB, épargne et capacité de financement des ménages, solde extérieur
            if not hasattr(self, "_rp0"):
                import m14_heterogeneite as H14
                self._rp0 = H14.revenus_primaires_nets(B)
            rev_prim = self._rp0 * fp["pib_nominal"] - fp["dividendes_non_residents"]
            if SPEC["interets_detenteurs"]:
                # C1 : écart de la charge d'intérêts à sa part du PIB de l'année de base (observée)
                int_pib0 = float(self.apu.loc[B, "d41pay"]) / float(m.pib_cp[B])
                A.setdefault("d41_ecart", {})[t] = fp["interets"] - int_pib0 * fp["pib_nominal"]
                rev_prim -= PART_INTERETS_RDM * A["d41_ecart"][t]
            if SPEC["comptes_exterieurs"] == "v3" and t > FIN_OBS_COMPTES and (t - 1) in A.get("pen", {}):
                # D8 (13 déc. 2026, spécification de l'audit A2) : revenus primaires tirés des stocks. (1) Revenus nets de la
                # position extérieure hors APU, P = PEN + dette publique détenue à l'étranger (g · D), au taux apparent des
                # passifs privés r_P, sur l'écart de P à sa part du PIB de 2025 ; (2) part des intérêts publics versée à
                # l'étranger portée de 0,50 à 0,55 (2023-2025 : 47,7 / 55,4 / 58,7 %). La prime de rendement δ sur les actifs
                # bruts (actifs ∝ PIB) est comprise dans le niveau de base. Comptabilité seulement.
                _P1 = A["pen"][t - 1] + PEN_G * A["dette_apu"][t - 1]
                _rp_prive = PEN_RP * (_P1 - A["P_part_2025"] * A["pib_nom_m"][t - 1])
                A.setdefault("rev_pen_prive", {})[t] = _rp_prive
                rev_prim += _rp_prive
                if SPEC["interets_detenteurs"]:
                    rev_prim -= (PEN_SI - PART_INTERETS_RDM) * A["d41_ecart"][t]
            if SPEC["comptes_exterieurs"] in ("v2", "v3"):
                # D7 (13 déc. 2026) : revenus secondaires nets reçus du reste du monde (B6G − B5G, moyenne 2023-2025 :
                # −1,73 % du PIB) et correction du niveau des revenus primaires (B5G observé 2023-2025 : 1,85 % du PIB contre
                # 3,06 % simulé, écart −1,21 point), constantes en part du PIB [D, Eurostat nasa_10_nf_tr]. Comptabilité
                # seulement : rev_prim n'entre dans aucune équation de comportement.
                rev_prim += (REVENUS_SECONDAIRES_RDM + ECART_REVENUS_PRIMAIRES) * fp["pib_nominal"]
            if SPEC.get("routage_flux_v2"):
                rev_prim += routage_part(ex, "ue_part_pib", t) * fp["pib_nominal"]
            A.setdefault("pi_idx", {})[t] = pi_idx
            prelev = routage_prelevements(ex, t, fp["pib_nominal"])
            A.setdefault("prelevements_patrimoine", {})[t] = prelev
            c_z = (1 - SPEC["fermeture_part_investissement"]) * z_dev * m.c[B] / dem0["C"]               # lot 2 : consommation de la fermeture (volume des comptes)
            c_nom = (C_cn + c_z) * pc
            i_men_nom = float(dl.i_cp[B]) * Imen / A["Imen"][B] * pi_idx
            ext = dict(rnb=fp["pib_nominal"] + rev_prim, revenus_primaires_nets=rev_prim, epargne_menages=rdb - c_nom,
                       taux_epargne=100 * (rdb - c_nom) / rdb, investissement_menages=i_men_nom,
                       # D8 : prélèvements sur le patrimoine (recettes ciblées « patrimoine », « finance », « fraude »,
                       # droits de succession) payés par les ménages sur leur épargne, sans effet sur la consommation
                       capacite_menages=rdb - c_nom - i_men_nom - prelev, prelevements_patrimoine=prelev,
                       # D7 (11 déc. 2026) : part des intérêts supplémentaires versée aux sociétés financières (banques,
                       # assureurs hors assurance-vie servie aux ménages), conservée en épargne (comptabilité seulement)
                       # D8 : avec les comptes extérieurs v3, la part versée à l'étranger passe à PEN_SI (S12 reçoit le reste)
                       # et les revenus de la position extérieure privée ont pour contrepartie résidente le secteur financier
                       # (convention [A] : intermédiation des actifs et passifs extérieurs privés)
                       capacite_s12_interets=((1 - (PEN_SI if SPEC["comptes_exterieurs"] == "v3" else PART_INTERETS_RDM)
                                               - PART_INTERETS_MENAGES) * A.get("d41_ecart", {}).get(t, 0.0)
                                              if SPEC["interets_detenteurs"] else 0.0)
                                             + A.get("rev_pen_prive", {}).get(t, 0.0)
                                             # L2-D8c : les dividendes reçus par les ménages et le reste du monde au-delà de ce
                                             # que paient les sociétés non financières sont versés par les sociétés financières
                                             - ((self.soc.part_men + self.soc.part_rdm - self.soc.kappa_s11) * self.soc.ecart_div(t)
                                                if (SPEC.get("dividendes_s12") and self.soc is not None and "div" in self.soc.etat
                                                    and t in self.soc.etat["div"]) else 0.0),
                       solde_exterieur=px * ((X_cn + z_ext * m.x[B] / dem0["X"]) if z_ext else X_cn) - pm_agg * M_cn + rev_prim)
            if SPEC["comptes_exterieurs"] == "v3":
                # PEN suivie dans le moteur (D8) : ancrée fin 2025 (Banque de France), cumul du solde extérieur corrigé de
                # l'écart statistique de base (D7, 0,29 point de PIB), sans valorisation (centrale de l'audit A2)
                A.setdefault("pib_nom_m", {})[t] = fp["pib_nominal"]
                A.setdefault("dette_apu", {})[t] = fp["dette"]
                if t == FIN_OBS_COMPTES:
                    A.setdefault("pen", {})[t] = PEN_2025 * fp["pib_nominal"]
                    A["P_part_2025"] = (A["pen"][t] + PEN_G * fp["dette"]) / fp["pib_nominal"]
                elif (t - 1) in A.get("pen", {}):
                    A["pen"][t] = A["pen"][t - 1] + ext["solde_exterieur"] - ECART_SOLDE_EXT_BASE * fp["pib_nominal"]
                ext["pen"] = A.get("pen", {}).get(t, np.nan)
            if "capital_v1" in SPEC["mecanismes"]:
                import m44_capital as _M44
                ext.update(_M44.sorties(A, t))
            _c4 = A.get("_c4", {}).get(t, {})
            ext["patrimoine_financier_menages"] = _c4.get("wf", np.nan)
            res.append(dict(annee=t, **ext, **offre, part_industrie=part_ind, emploi_industrie=sum(n_br[b] for b in IND),
                            vol_industrie=sum(q_br[b] for b in IND) / sum(H[b]["q"][B] for b in IND), supplement_demande_fermeture=Z_dem, phi_imports=phi, phi_en_butee=float(phi > 0.999 * SPEC["phi_borne_haute"]), conso_fermeture=c_z, export_fermeture=z_ext * m.x[B] / dem0["X"], tuc_industrie=tuc_m, revenus_patrimoine_menages=A["d4"][t], ebe_menages=A["ebe"][t], pib=A["pib"][t], c=C_cn, x=X_cn, m=M_cn, fbcf=m.fbcf[B] * I_tot / dem0["I"], emploi=emploi, chomage=u_cur,
                            salaire=w, pc=pc, prix_fbcf_idx=A["pi_idx"][t], pva_m=pva_m, px=px, rdb=rdb, phi=phi, **fp,
                            **({"ecart_offre": 100 * gs_A, "offre_exogene": 100 * s_A}
                               if (SPEC["investissement_cible"] == "anticipee" or SPEC["conso_revenu"] == "permanent") else {})))
            if points is not None and t in points:
                import copy as _copy
                import types as _types
                _loc = {_n: _v for _n, _v in locals().items() if _n in _NOMS_REPRISE_SET and _v is not _ABSENT
                        and not isinstance(_v, _types.FunctionType)}
                points[t] = _copy.deepcopy({"annee": t, "locaux": _loc,
                                            "self": {_k: getattr(self, _k) for _k in _ATTRS_REPRISE if hasattr(self, _k)}})
        self.H, self.A = H, A
        E.SIGMA_TRAVAIL, E.PHILLIPS = sauv_glob
        return pd.DataFrame(res).set_index("annee")

    def _postes_publics(self, ex, t):
        """L2-G2 (13 déc. 2026) : variation de production des produits non marchands (vecteur, M€ de l'année de base) qui
        réduit la valeur ajoutée non marchande du coût en VA des postes, à achats intermédiaires inchangés (convention des
        comptes nationaux : volume non marchand = somme des coûts). L'emploi non marchand, proportionnel à la VA de ses
        sous-branches, baisse alors du nombre de postes ; la rémunération publique (d1p ∝ emploi non marchand) suit."""
        pp = getattr(ex, "postes_publics", None)
        if pp is None or float(pp.get(t, 0.0)) == 0.0:
            return None
        nm = (self.br_prod == "NM") & (self.struct["G"] > 0)
        e = np.where(nm, self.struct["G"], 0.0)
        e = e / e.sum()
        # échelle s telle que la baisse d'emploi non marchand calculée par M8 (emploi ∝ VA de chaque sous-branche, avec sa
        # productivité tendancielle) soit égale au nombre de postes : Δn = s · Σ_g n_g(t)/va0_g · Σ_{i∈g} av_i e_i
        if SPEC["non_marchand"] == "branches":
            emplois_par_s = sum(v["n0"] * np.exp(-v["g"] * (t - self.B)) / v["va0"] * float((self.av * e)[v["idx"]].sum())
                                for v in self._preparer_nm().values())
        else:
            emplois_par_s = float(self.n_nm0) / self.va_br0["NM"] * float((self.av * e).sum())
        return e * float(pp.get(t, 0.0)) / emplois_par_s

    def _leontief_base(self, dem):
        self.dem = dem
        x, M, Ad, Am = self._leontief(1.0, np.ones(len(self.P)))
        return x, M, Ad, Am

    # ---------------------------------------------------------------------------------------------------------------
    def _prest_idx(self, ex, t, A, pc):
        """Indice (base B) des prestations en espèces hors chômage, COMMUN au revenu des ménages et aux dépenses publiques :
        volume exogène × prix à la consommation de t−1 (règle légale : inflation moyenne des 12 derniers mois).
        Options de test (défaut inactif) : Z3 bis, prix de l'année (en écart à l'ancrage) ; Z3, indexation partielle k
        sur l'écart de prix à la référence."""
        B = self.B
        prest = (A["pc"][t - 1] / A["pc"][B]) * float(ex.prestations_volume[t]) / float(ex.prestations_volume[B])
        anc = getattr(ex, "_ancrage_fp", None)
        if int(SPEC.get("regle_prestations_retard", 1)) == 0 and anc is not None and t >= 2027 and t in anc.index and (t - 1) in anc.index:
            prest *= (pc / float(anc.pc[t])) / (A["pc"][t - 1] / float(anc.pc[t - 1]))
        k = float(SPEC.get("indexation_prestations_k", 1.0))
        if k != 1.0 and getattr(ex, "_pc_reference", None) is not None and (t - 1) in ex._pc_reference.index:
            prest *= (A["pc"][t - 1] / float(ex._pc_reference[t - 1])) ** (k - 1.0)
        return prest

    def _rdb(self, t, w, n_br, niv, hist_vol, A, ex, pc, mb):
        """Revenu disponible brut des ménages (M€ courants), composantes indexées :
        rémunérations ∝ masse salariale (salaire par tête × emploi salarié, toutes branches, non marchand compris) ;
        revenu mixte et loyers imputés, revenus du patrimoine, transferts divers, autres ∝ PIB nominal (approché) ;
        prestations : indexées sur les prix de l'année précédente × volume exogène + allocations chômage ∝ chômeurs ;
        cotisations ∝ rémunérations ; impôts ∝ (rémunérations + revenu mixte + patrimoine + prestations)."""
        B = self.B
        emploi_t = sum(n_br.values()) + niv["n_nm"] + self._extra(ex, "emploi_additionnel", t)
        masse = self._idx_masse(A, t, w, n_br, niv["n_nm"], self._extra(ex, "emploi_additionnel", t))
        pib_nom = A["pib_nom_idx"][t]                         # PIB nominal (indice, base B)
        prest = self._prest_idx(ex, t, A, pc)
        d1 = mb.d1 * masse + (_niv(ex, "salaire_public", t)) * self.apu.loc[B].d1pay * self._idx_w_public(A, t, w) * (niv["n_nm"] / self.n_nm0)
        ebe, d4 = self._revenus_patrimoine(t, A, ex, pc)
        if SPEC["interets_detenteurs"]:
            d4 = d4 + PART_INTERETS_MENAGES * A.get("d41_ecart", {}).get(t - 1, 0.0)      # C1 (assurance-vie, un an de retard)
        autres = ebe + d4 + (mb.d7 + mb.autres) * pib_nom
        mm = ex.mesure_menages or {}
        d62 = mb.d62 * prest + self._extra(ex, "ajust_prestations", t) + mm.get("prestations", 0.0) * self._idx_mesure(mm, pib_nom, t) \
            + self._are(ex, t, niv, A, emploi_t)
        autres += self._profits(ex, t, pib_nom)["menages"]
        d61 = mb.d61 * masse * (1 if ex.taux_cotisations is None else float(ex.taux_cotisations.get(t, 1.0)))
        base_imp = (mb.d1 * masse + ebe + d4 + d62)
        d5 = mb.d5 * base_imp / (mb.d1 + mb.ebe + mb.d4 + mb.d62) + mm.get("impots", 0.0) * self._idx_mesure(mm, pib_nom, t) \
            + _niv(ex, "impots_menages_pib", t) / 100 * self.macro.pib_cp[self.B] * pib_nom
        # D8 : part « masse salariale publique » du coût public d'une hausse du SMIC, versée aux agents publics (ménages)
        r_men = (routage_part(ex, "smic_menages_part_pib", t)
                 + (routage_part(ex, "exoneration_menages_part_pib", t) if SPEC.get("routage_flux_v2") else 0.0)) \
            * self.macro.pib_cp[self.B] * pib_nom
        return d1 + autres + d62 - d61 - d5 + r_men

    def _are(self, ex, t, niv, A, emploi_t):
        """v0.7 : variation des allocations chômage due à la variation du nombre de chômeurs par rapport à l'année de base
        (M€ courants, indexées sur le salaire moyen). Stabilisateur automatique."""
        B = self.B
        if not hasattr(self, "_chom0"):
            self._chom0 = float(self.macro.chomage[B]) / 100 * float(A["emploi"][B]) / (1 - float(self.macro.chomage[B]) / 100)
        pa = float(ex.population_active[t]) if t in ex.population_active.index else emploi_t / (1 - 0.075)
        chom = max(pa - emploi_t, 0.0)
        return DEPENSE_ARE_BASE * float(self.macro.pib_cp[B]) * (chom / self._chom0 - 1) * (A["w"].get(t, A["w"][t - 1]) / A["w"][B])

    def _profits(self, ex, t, pib_nom=None):
        """Supplément de profits après impôt dû aux mesures (M€ courants) et sa répartition (M14) : dividendes reçus par
        les ménages résidents, versés aux non-résidents, conservés par les entreprises."""
        mm = ex.mesure_menages or {}
        g = mm.get("profits", 0.0)
        if not g:
            return {"menages": 0.0, "non_residents": 0.0, "conserve": 0.0, "autres_residents": 0.0}
        if self.soc is not None:
            # phase 4.3 : le supplément de profit entre dans le résultat de S11 (M21) ; sa distribution aux ménages et au
            # reste du monde passe par la règle de distribution du compte (pas de second canal M14)
            if pib_nom is None:
                pib_nom = self.A_courant["pib_nom_idx"][t]
            return {"menages": 0.0, "non_residents": 0.0, "autres_residents": 0.0, "brut": g * self._idx_mesure(mm, pib_nom, t),
                    "conserve": g * self._idx_mesure(mm, pib_nom, t) * (1 - self.soc.kappa_s11 * self.soc.rho_B)}
        if pib_nom is None:
            pib_nom = self.A_courant["pib_nom_idx"][t]
        import m14_heterogeneite as H14
        montee = min(1.0, max(0.0, (t - mm.get("debut", 0) + 1) / 3))    # distribution progressive (3 ans)
        part = H14.DISTRIBUTION_PROFITS[mm.get("variante_distribution", "central")] * montee
        return H14.dividendes_menages(g * self._idx_mesure(mm, pib_nom, t), part)

    def _conso_effectif(self, ex, t):
        """Correction du revenu pris en compte par l'équation de consommation (M14) : profil des propensions par décile
        appliqué aux gains et pertes de la microsimulation, propension du dernier centile pour les dividendes."""
        mm = ex.mesure_menages or {}
        if not mm and not SPEC.get("conso_effectif_reference"):
            # L6-02 (13 déc. 2026) : sans ce drapeau, le terme des dividendes ci-dessous n'est appliqué qu'aux variantes
            # comportant une mesure microsimulée (pas à la référence) : biais d'environ −2 Md€ de revenu effectif
            return 0.0
        import m14_heterogeneite as H14
        pib_nom = self.A_courant["pib_nom_idx"][t]
        v = mm.get("conso", 0.0) * self._idx_mesure(mm, pib_nom, t) if mm else 0.0
        if mm.get("conso_serie"):
            # moteur dynamique (M34) : correction annuelle issue de la microsimulation dynamique (M€ courants), qui
            # remplace la correction statique ci-dessus (mise à zéro par M34) ; absente par défaut (v1.2 inchangée)
            v += float(mm["conso_serie"].get(t, 0.0))
        if self.soc is not None:
            # dividendes concentrés au sommet de la distribution : propension du dernier centile sur l'écart des dividendes
            # reçus par les ménages (compte des sociétés)
            v += self.soc.part_men * self.soc.ecart_div(t, pib_nom) * (H14.facteur_top1(mm.get("variante_pmc", "central")) - 1) if t in self.soc.etat["div"] else 0.0
        else:
            v += self._profits(ex, t, pib_nom)["menages"] * (H14.facteur_top1(mm.get("variante_pmc", "central")) - 1)
        return v

    def _tuc(self, b, t, q, H):
        """TUC simulé : TUC_B × (production / production de base) / (capacité / capacité de base), capacité ∝ capital
        installé en début d'année × exp(g_cap (t − B))."""
        B = self.B
        cap = (H[b]["k"][t - 1] / H[b]["k"][B - 1]) * np.exp(self.g_cap[b] * (t - B))
        if SPEC["capacites"] == "capital_desire" and getattr(self, "A_courant", None) is not None:
            # phase 4.2 (A.2) : capacité = production réalisable au capital DÉSIRÉ. Un coût d'usage plus élevé réduit le
            # capital désiré par unité produite (multiplicateur m_cu de l'investissement) : un capital plus bas n'est alors
            # pas une tension (incohérence démontrée : choc de taux permanent → dérive des prix industriels).
            cap = cap / self.A_courant["mcu"].get(t - 1, 1.0)
        return self.tuc_B[b] * (q / H[b]["q"][B]) / cap

    def _idx_mesure(self, mm, pib_nom, t):
        """Montant d'une mesure évaluée sur les revenus de l'année mm["annee"], indexé sur le PIB nominal simulé ;
        nul avant l'année mm["debut"]."""
        if t < mm.get("debut", 0):
            return 0.0
        a = mm.get("annee", self.B)
        return pib_nom * self.macro.pib_cp[self.B] / self.macro.pib_cp[a]

    @staticmethod
    def _extra(ex, nom, t):
        if nom == "emploi_additionnel" and ex.fermeture_offre and not getattr(ex, "retention_seniors", False):
            return 0.0      # avec fermeture d'offre, les actifs supplémentaires sont absorbés par la production
        # refonte v2 (V2-02) : `retention_seniors` — la part k des actifs seniors supplémentaires reste dans son emploi
        # (estimation sur le relèvement de 2010) ; elle est comptée en emploi et en masse salariale, la fermeture ne porte
        # que sur la part restante. Leur valeur ajoutée est comptée si va_seniors est renseigné (_facteur_va_seniors).
        v = getattr(ex, nom, None)
        return 0.0 if v is None else float(v.get(t, 0.0))

    def _facteur_va_seniors(self, ex, t, A):
        """Refonte v2 (V2-04) : valeur ajoutée des seniors maintenus dans leur emploi (Exogenes.emploi_additionnel, avec
        retention_seniors). Facteur multiplicatif sur la VA marchande (volume et valeur) : 1 + f · e / N_m(B), avec f la
        productivité relative des seniors maintenus [H : 1 = productivité apparente moyenne] et N_m(B) l'emploi marchand
        de l'année de base. Approche comptable (DG Trésor, COR 2026 doc 2) : la production supplémentaire est supposée
        trouver preneur à prix inchangés ; sa contrepartie en demande n'est pas modélisée (limite documentée, V2-04).
        Inactif (facteur 1) si va_seniors est None : v1.2 et p5abs inchangés."""
        f = getattr(ex, "va_seniors", None)
        if f is None or not getattr(ex, "retention_seniors", False):
            return 1.0
        e = self._extra(ex, "emploi_additionnel", t)
        if e == 0.0:
            return 1.0
        nm_B = A["emploi"][self.B] - float(self.n_nm0)
        return 1.0 + float(f) * e / nm_B

    def _revenus_patrimoine(self, t, A, ex, pc):
        """Excédent et revenu mixte, revenus de la propriété nets des ménages.
        Par défaut : indexés sur le PIB nominal. Option `Exogenes.patrimoine_endogene` : équations estimées (lot 7), qui
        dégradent la rétrosimulation 2015-2019 (revenu disponible −2,3 % au lieu de +0,1 %, la hausse des dividendes de
        2018 liée au prélèvement forfaitaire unique n'étant pas expliquée) et n'améliorent que peu 2023-2024."""
        if not ex.patrimoine_endogene:
            idx = A["pib_nom_idx"][t]
            d4 = self.men.d4[self.B] * idx
            if self.soc is not None and t > self.B:
                # phase 4.3 : la composante « dividendes » suit les dividendes distribués (M21) au lieu du PIB nominal
                self.soc.dividendes(t)
                d4 += self.soc.part_men * self.soc.ecart_div(t, idx)
            return [self.men.ebe[self.B] * idx, d4]
        out = []
        pibn_t = self.macro.pib_cp[self.B] * A["pib_nom_idx"][t]
        pibn_1 = self.macro.pib_cp[self.B] * A["pib_nom_idx"][t - 1] if (t - 1) in A["pib_nom_idx"] and t - 1 > self.B else self.macro.pib_cp[t - 1]
        r1 = float(ex.taux_long.get(t - 1, ex.taux_long.iloc[-1]))
        for poste in ("ebe", "d4"):
            rr = self.eq["revenus_" + poste].res.params
            y1 = A[poste][t - 1]
            dy = (rr["const"] + rr["dpibn"] * np.log(pibn_t / pibn_1) + rr["dpc"] * np.log(pc / A["pc"][t - 1])
                  + rr["ecm_1"] * (np.log(y1) - np.log(pibn_1)) + rr["r_1"] * r1)
            out.append(y1 * np.exp(dy + self.c_rev[poste]))
        return out

    def _finances(self, t, A, niv, mb, ab, ex, w, n_br, n_nm, pc, pib_vol, q_br, pva):
        """Administrations publiques, taux apparents de l'année de base. Recettes :
        impôts sur la production et les importations ∝ consommation nominale ; impôts sur le revenu et le patrimoine =
        part ménages (∝ base imposable des ménages) + impôt sur les sociétés (∝ EBE des branches marchandes × taux d'IS) ;
        cotisations ∝ masse salariale ; autres recettes ∝ PIB nominal. Dépenses : rémunérations publiques ∝ salaire moyen
        × emploi non marchand ; autres consommations ∝ volume × prix ; prestations ; intérêts = taux apparent × dette."""
        B = self.B
        emploi_t = sum(n_br.values()) + n_nm + self._extra(ex, "emploi_additionnel", t)
        masse = self._idx_masse(A, t, w, n_br, n_nm, self._extra(ex, "emploi_additionnel", t))
        pib_nom = A["pib_nom_idx"][t]
        # D8 : la consommation de fermeture achetée par les ménages au prix d'acquisition paie les impôts sur les produits
        cons_nom = (A["C"][t] + A.get("c_z_vol", {}).get(t, 0.0)) / A["C"][B] * pc / A["pc"][B]
        prest = self._prest_idx(ex, t, A, pc)        # même indice que le revenu des ménages (_rdb)
        _anc = getattr(ex, "_ancrage_fp", None)
        _anc_ok = _anc is not None and t >= 2027 and t in _anc.index and (t - 1) in _anc.index
        if _anc_ok:
            # mandat Z3 bis : écarts relatifs à l'ancrage (égaux à 1 dans la trajectoire d'ancrage elle-même)
            _r_pc = pc / float(_anc.pc[t])
            _r_ppib = (self.macro.pib_cp[B] * A["pib_nom_idx"][t] / A["pib"][t]) / float(_anc.pib_nominal[t] / _anc.pib[t])
            _r_yn = self.macro.pib_cp[B] * A["pib_nom_idx"][t] / float(_anc.pib_nominal[t])
            _r_wr1 = (A["w"][t - 1] / A["pc"][t - 1]) / float(_anc.salaire[t - 1] / _anc.pc[t - 1])
        # EBE des branches marchandes (approché : VA nominale − rémunérations imputées)
        ebe_m = sum(q_br[b] * pva[b] for b in self.BR) - sum(self.H[b]["cn"][B] * w / A["w"][B] * self._coin_cout(ex, t) * n_br[b] for b in self.BR)
        if SPEC.get("routage_flux"):
            # D8 (audit A1) : les seniors maintenus ou sortis (emploi_additionnel) sont payés par les entreprises : leur
            # salaire (coût moyen par emploi marchand) sort de l'EBE.
            # Auparavant le salaire n'apparaissait que dans le revenu des ménages.
            e_s = self._extra(ex, "emploi_additionnel", t)
            if e_s:
                # salaire versé = exactement la rémunération (D1) que le compte des ménages leur attribue
                cout_moy = float(mb.d1) * (masse - self._idx_masse(A, t, w, n_br, n_nm, 0.0)) / e_s
                # la valeur ajoutée des seniors (facteur va_seniors) n'a pas de contrepartie en demande (V2-04) : elle n'est
                # vendue à personne et n'entre donc pas dans l'EBE ; seul le salaire versé est un flux entre secteurs
                ebe_m -= cout_moy * e_s
        ebe_m0 = sum(self.hist[b].va_cp[B] for b in self.BR) - sum(self.hist_cout[b].wb[B] / self.hist[b].ns[B] * self.hist[b].n[B] for b in self.BR)
        tau, tau0 = float(ex.taux_is.get(t, ex.taux_is.iloc[-1])), float(ex.taux_is.get(B, 25.0))
        is0 = 0.15 * ab.d5rec                                   # part de l'IS dans les impôts courants sur le revenu (≈ 15 % ; ordre de grandeur, à caler sur les comptes de l'État)
        # v0.7 : transfert de bénéfices des groupes (semi-élasticité de la base au taux)
        corr_tb = (1 - _par(ex, "PART_IS_MULTINAT") * (1 - np.exp(-_par(ex, "SEMI_ELAST_IS") * (tau - tau0) / 100)))
        is_t = is0 * (ebe_m / ebe_m0) * (tau / tau0) * corr_tb
        soc_out = {}
        if self.soc is not None:
            # phase 4.3 : IS = IS de S11 (compte des sociétés, assis sur le résultat courant avant impôt) + IS de S12 (∝ PIB
            # nominal) ; la part « sociétés » des impôts courants reçus par les APU est celle des comptes de secteurs
            sb = self.soc.b
            is0 = float(sb.is_ + sb.is_s12)
            va_m0 = sum(self.hist[b].va_cp[B] for b in self.BR)
            soc_out = self.soc.compte(t, ebe_m / ebe_m0, pib_nom, sum(q_br[b] * pva[b] for b in self.BR) / va_m0,
                                      A["fbcf_ent_ratio"][t] + routage_fbcf(ex, t, A) / float(sb.fbcf),
                                      float(ex.taux_long.get(t, ex.taux_long.iloc[-1])),
                                      *((float(ex.taux_is_apparent[t]) / float(ex.taux_is_apparent[B]), 1.0)
                                        if ex.taux_is_apparent is not None and t in ex.taux_is_apparent.index else (tau / tau0, corr_tb)),
                                      mesure_profits=self._profits(ex, t, pib_nom).get("brut", 0.0)
                                      + (routage_part(ex, "smic_profits_part_pib", t)
                                         + (routage_part(ex, "impots_production_s11_part_pib", t) if SPEC.get("routage_flux_v2") else 0.0))
                                      * float(self.macro.pib_cp[B]) * pib_nom,
                                      taux_court=(float(ex.taux_court[t]) if ex.taux_court is not None and t in ex.taux_court.index else None),
                                      fiscalite=(ex.variante_societes or {}).get("fiscalite"))
            is_t = soc_out["is_s11"] + float(sb.is_s12) * pib_nom
            soc_out = {k: v for k, v in soc_out.items()}
        mm = ex.mesure_menages or {}
        d5_men = (ab.d5rec - is0) * (mb.d1 * masse + A["ebe"][t] + A["d4"][t] + mb.d62 * prest) / (mb.d1 + mb.ebe + mb.d4 + mb.d62)
        # refonte v2 : progressivité de l'impôt sur le revenu, en écart à la référence (barème indexé sur les prix : seule la
        # croissance du revenu réel par actif relève le taux moyen). Élasticité de l'IR à sa base PROG_IR_ELAST [L],
        # part de l'IR dans les impôts courants des ménages PROG_PART_IR [D].
        base_nom = (mb.d1 * masse + A["ebe"][t] + A["d4"][t] + mb.d62 * prest)
        base_reelle_actif = base_nom / pc / float(ex.population_active[t])
        prog_ir = 0.0
        if getattr(ex, "base_ir_reference", None) is not None and t in ex.base_ir_reference:
            prog_ir = (PROG_IR_ELAST - 1) * PROG_PART_IR * d5_men * np.log(base_reelle_actif / float(ex.base_ir_reference[t]))
            d5_men += prog_ir
        d5_men += mm.get("impots", 0.0) * self._idx_mesure(mm, pib_nom, t) + _niv(ex, "impots_menages_pib", t) / 100 * self.macro.pib_cp[self.B] * pib_nom
        # V7-03 (audit V7) : seule la part de D2 assise sur la consommation des ménages (TVA, accises) suit la
        # consommation ; le reste (TVA sur les APU et l'investissement des ménages, droits divers) suit le PIB nominal
        d2 = ab.d2rec * (PART_D2_CONSO * cons_nom + (1 - PART_D2_CONSO) * pib_nom) * (1 + _niv(ex, "impots_produits", t))
        d61 = ab.d61rec * masse * (1 if ex.taux_cotisations is None else float(ex.taux_cotisations.get(t, 1.0)))
        autres_r = (ab.tr - ab.d2rec - ab.d5rec - ab.d61rec) * pib_nom
        tr = d2 + d5_men + is_t + d61 + autres_r
        d1p = ab.d1pay * self._idx_w_public(A, t, w) * (n_nm / self.n_nm0) * (1 + _niv(ex, "salaire_public", t))
        if _anc_ok and float(SPEC.get("regle_salaire_public_theta") or 0.0):
            d1p *= _r_wr1 ** float(SPEC["regle_salaire_public_theta"])
        g_vol = float(ex.conso_publique[t]) / float(ex.conso_publique[B])
        p3_autres = (ab.p3 - ab.d1pay) * g_vol * pc / A["pc"][B]
        if _anc_ok and SPEC.get("regle_achats_publics", "prix_conso") == "prix_pib":
            p3_autres *= _r_ppib / _r_pc
        are_t = self._are(ex, t, niv, A, emploi_t)
        d62 = ab.d62pay * prest + self._extra(ex, "ajust_prestations", t) + mm.get("prestations", 0.0) * self._idx_mesure(mm, pib_nom, t) \
            + are_t
        if SPEC["dette"] == "cohortes":
            d41 = self._charge_cohortes(t, niv, ex, pc, A)
            niv["taux_app"] = d41 / niv["dette"]
        else:
            # taux apparent de la dette : rejoint progressivement le taux de marché (renouvellement d'environ 1/8 par an)
            if "taux_app" not in niv:
                niv["taux_app"] = ab.d41pay / self.apu.dette[B - 1]
            niv["taux_app"] += (max(float(ex.taux_long.get(t, ex.taux_long.iloc[-1])), 0.0) / 100 - niv["taux_app"]) / 8
            d41 = niv["taux_app"] * niv["dette"]
        ratio0 = (ab.te - ab.p3 - ab.d62pay - ab.d41pay) / self.macro.pib_cp[B]
        ratio = ratio0 if ex.autres_depenses_pib is None else float(ex.autres_depenses_pib.get(t, ratio0))
        autres_d = ratio * self.macro.pib_cp[B] * pib_nom      # subventions, investissement public, autres transferts
        if _anc_ok and SPEC.get("regle_autres_depenses", "pib_nominal") != "pib_nominal":
            # base nominale d'ancrage revalorisée par les seuls PRIX (le ratio, porteur des mesures, est conservé)
            if SPEC["regle_autres_depenses"] == "desagregee":
                # arbitrage Z3b : parts des sous-postes (Eurostat 2024) × indice propre à chacun
                _r_pi = A["pi_idx"][t] / float(_anc.prix_fbcf_idx[t])
                _idx = {"prix_pib": _r_ppib, "prix_conso": _r_pc, "prix_fbcf": _r_pi, "pib_nominal": _r_yn}
                autres_d *= sum(part * _idx[k] for k, part in SPEC["autres_depenses_parts"].items()) / _r_yn
            else:
                autres_d *= (_r_ppib if SPEC["regle_autres_depenses"] == "prix_pib" else _r_pc) / _r_yn
        pibn = self.macro.pib_cp[B] * pib_nom
        tr += _cal(ex, "recettes", t) / 100 * pibn
        te = d1p + p3_autres + d62 + d41 + autres_d + _cal(ex, "depenses", t) / 100 * pibn
        sv = getattr(ex, "subvention_salaires", None)
        if sv is not None and getattr(ex, "subvention_en_depense", False):
            s_B = float(sv.get(B, 0.0))
            te += float(sv.get(t, 0.0)) * sum(self.H[b]["cn"][B] / (1 - s_B) * w / A["w"][B] * n_br[b] for b in self.BR)
        if SPEC["dette"] == "cohortes":
            for _ in range(4):                                # besoin de financement de l'année, charge d'intérêts comprise
                d41_n = self._charge_cohortes(t, niv, ex, pc, A, deficit=te - tr)
                te, d41 = te + d41_n - d41, d41_n
            niv["taux_app"] = d41 / niv["dette"]
        solde = tr - te
        niv[("solde", t)] = solde                               # v0.9 : besoin de financement de l'année (cohortes)
        niv["dette"] = niv["dette"] - solde + _cal(ex, "dette", t)
        return dict(recettes=tr, depenses=te, solde=solde, solde_pib=solde / pibn * 100, dette=niv["dette"], dette_pib=niv["dette"] / pibn * 100,
                    is_=is_t, dividendes_non_residents=(soc_out["dividendes_rdm_ecart"] if soc_out else self._profits(ex, t, pib_nom)["non_residents"]), cotisations=d61, tva_etc=d2, prestations=d62, interets=d41, pib_nominal=pibn,
                    taux_apparent=niv["taux_app"] * 100,
                    # phase 4.2 : marges des branches marchandes (EBE approché = VA nominale − coût du travail employeur)
                    ebe_marchand=ebe_m, va_marchande_nom=sum(q_br[b] * pva[b] for b in self.BR),
                    taux_marge=100 * ebe_m / sum(q_br[b] * pva[b] for b in self.BR),
                    # refonte v2 (V2-02) : composantes publiées pour la décomposition des soldes
                    fp_impots_menages=d5_men, fp_autres_recettes=autres_r, fp_remunerations_publiques=d1p,
                    fp_conso_publique_hors_remun=p3_autres, fp_autres_depenses=autres_d, fp_are=are_t,
                    fp_pensions_ajust=self._extra(ex, "ajust_prestations", t), fp_prestations_base=ab.d62pay * prest,
                    fp_base_ir_reelle_actif=base_reelle_actif, fp_progressivite_ir=prog_ir, **soc_out)


def exogenes_observes(mod: Modele, annees) -> Exogenes:
    """Exogènes observés (pour les tests rétrospectifs)."""
    m, T = mod.macro, mod.tables
    an = list(range(mod.B - 3, max(annees) + 1))
    pm = {}
    for p in mod.P:
        idx, v = {mod.B: 1.0}, 1.0
        for t in range(mod.B + 1, max(annees) + 1):
            c = float(T["OFFRE"].get(("P7", p, str(t)), np.nan)); y = float(T["OFFRE_PYP"].get(("P7", p, str(t)), np.nan))
            g = c / y if (c > 50 and y > 0) else (m.p_m[t] / m.p_m[t - 1])
            v *= g; idx[t] = v
        pm[p] = idx
    prix_import = pd.DataFrame(pm)
    em = mod.emp
    pop_act = em.emploi / (1 - m.chomage.reindex(em.index) / 100)
    from statsmodels.tsa.filters.hp_filter import hpfilter
    _, u_star = hpfilter(m.chomage.loc[1980:2025].dropna(), lamb=100)
    autres_I = (m.fbcf - sum(mod.panel[mod.panel.branche == b].set_index("annee").i for b in S.BRANCHES))
    # hors investissement des ménages (endogène, équation de logement) : volume = valeur / prix de la FBCF
    dl = mod.eq["logement"].data
    autres_I = (autres_I - (dl.i_cp / m.p_fbcf.reindex(dl.index)).reindex(autres_I.index)).dropna()
    men = mod.men
    prest_vol = (men.d62 / (m.p_c.reindex(men.index).shift(1))).ffill()
    apu = mod.apu
    autres_dep = (apu.te - apu.p3 - apu.d62pay - apu.d41pay) / m.pib_cp
    return Exogenes(autres_depenses_pib=autres_dep, demande_mondiale=m.ue_m, prix_mondial=m.p_ue_m, prix_import=prix_import, conso_publique=m.g,
                    autres_investissements=autres_I, population_active=pop_act, chomage_structurel=u_star,
                    taux_long=m.taux_long, taux_is=S.taux_is(), prestations_volume=prest_vol)


def exogenes_projection(mod: Modele, annees, **modifs) -> Exogenes:
    """Compte central conventionnel (et non une prévision) : exogènes prolongés à des rythmes moyens.
    Demande mondiale +3 %/an, prix mondiaux et d'importation +1,5 %/an, consommation publique et autres investissements
    +1 %/an en volume, population active +0,3 %/an, chômage structurel 7,5 %, taux long 3,2 %, taux d'IS inchangé,
    prestations +1,2 %/an en volume (vieillissement), dépenses publiques autres constantes en part du PIB ;
    fermeture d'offre ρ = 0,15 avec amortissement 0,3 (décision A12 ; ρ = 0 pour le modèle de demande pur)."""
    B, m = mod.B, mod.macro
    ans = list(range(B - 3, max(annees) + 1))
    obs = exogenes_observes(mod, [B])
    def prol(serie, g):
        s = serie.copy().astype(float)
        for t in ans:
            if t > B:
                s[t] = s[t - 1] * (1 + g)
        return s
    pm = pd.DataFrame({p: {t: (1.015 ** (t - B) if t >= B else 1.0) for t in ans} for p in mod.P})
    ex = Exogenes(demande_mondiale=prol(m.ue_m, 0.03), prix_mondial=prol(m.p_ue_m, 0.015), prix_import=pm,
                  conso_publique=prol(m.g, 0.01), autres_investissements=prol(obs.autres_investissements, 0.01),
                  population_active=prol(obs.population_active, 0.003),
                  chomage_structurel=pd.Series({t: 7.5 for t in ans}), taux_long=pd.Series({t: (m.taux_long[t] if t <= B else 3.2) for t in ans}),
                  taux_is=pd.Series({t: (S.taux_is().get(t, 25.83)) for t in ans}), prestations_volume=prol(obs.prestations_volume, 0.012),
                  fermeture_offre=RHO_DEFAUT)
    for k, v in modifs.items():
        setattr(ex, k, v)
    return ex
