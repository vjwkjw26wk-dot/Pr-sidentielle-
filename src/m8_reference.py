"""Compte de référence « à politique inchangée » (version 1.0, novembre 2026).

Remplace le compte central conventionnel de `m8_modele.exogenes_projection` (exogènes prolongés à rythmes moyens,
non recalé) par une trajectoire :
1. recalée sur les comptes observés 2023-2025 (Insee, comptes annuels publiés en mai 2026) : des termes de calage
   (`Exogenes.calage`) sont ajoutés aux équations de consommation, d'investissement, d'exportations, d'importations,
   d'emploi, de prix et de salaires, et aux recettes, dépenses et à la dette publiques, pour reproduire l'observé ;
2. calée de 2026 à 2031 sur les projections du FMI (Perspectives de l'économie mondiale, octobre 2026) pour la
   croissance, le chômage et l'inflation (solde public : 2026 seulement), puis sur les hypothèses de long terme du COR
   (productivité +0,7 %/an, chômage convergeant vers 7 %) ; les finances publiques sont calculées par le modèle ;
3. sans nouvelle mesure après la loi de finances 2026, avec les exogènes suivants :
   - démographie (Insee, projection centrale 2021) : population active et masse des pensions de droit direct par
     génération (module M9, législation actuelle, revalorisation sur les prix) ;
   - environnement international : croissance de la zone euro et inflation selon le FMI (2027-2031, puis dernier
     rythme), demande adressée = 1,5 × croissance de la zone euro (hypothèse) ;
   - taux de l'OAT à 10 ans maintenu au dernier niveau mensuel observé (Eurostat), le taux apparent de la dette le
     rejoignant progressivement ;
   - consommation publique en volume et prestations hors pensions à leur rythme moyen 2011-2019 ;
   - les termes de calage des recettes et des dépenses (en points de PIB) restent à leur valeur de 2026 ;
   - termes de rappel des équations ancrés sur l'écart à l'équilibre constaté fin 2025 (`Exogenes.ancrage`).
Documentation : doc/M8_reference.md.
Ce n'est pas une prévision : c'est le point de comparaison commun à toutes les mesures, avec ses propres incertitudes.
"""
from __future__ import annotations

import copy
import json
import pathlib

import numpy as np
import pandas as pd

import m8_modele as M8
from telechargement import telecharger

RACINE = pathlib.Path(__file__).resolve().parents[1]
FIN_OBSERVE = 2025
ANNEE_FMI = 2026               # première année projetée (calage du solde public)
FIN_FMI = 2031                 # dernière année des projections du FMI
ELAST_COMMERCE = 1.5           # demande adressée / croissance de la zone euro (hypothèse D)
CALER_PIB_FMI = False          # 2026 : calage sur la croissance du FMI (sinon : chômage, inflation et solde seulement)
PRODUCTIVITE_LT = 0.7          # croissance de long terme de la productivité par tête, % (hypothèse centrale du COR, 2025-2026)
CONVERGENCE_PRODUCTIVITE = 4   # années pour passer du rythme 2026 à la cible
# Lot 2 (13 déc. 2026) : productivité de long terme corrigée du ralentissement de l'effet de composition du travail
# (renouvellement des générations, M36 : contribution à la productivité 0,17 pt/an en 2025, 0,02 en 2046 [D RP 2022 ;
# H structure d'éducation des jeunes générations figée]). False : PRODUCTIVITE_LT constante (convention du COR).
PRODUCTIVITE_COMPOSITION = False


def productivite_lt(a):
    """Croissance de long terme de la productivité par tête (%), année a."""
    if not PRODUCTIVITE_COMPOSITION:
        return PRODUCTIVITE_LT
    import m36_competences as M36
    global _QT
    if "_QT" not in globals():
        _QT = M36.qualite_travail().contribution_productivite_pct
    return PRODUCTIVITE_LT - (float(_QT[2025]) - float(_QT.get(a, _QT.iloc[-1])))
INDICATEURS_FMI = ["NGDP_RPCH", "LUR", "PCPIPCH", "GGXCNL_NGDP", "GGXWDG_NGDP"]
LIBELLES_FMI = {"NGDP_RPCH": "Croissance du PIB (%)", "LUR": "Taux de chômage (%)", "PCPIPCH": "Inflation (IPCH, %)",
                "GGXCNL_NGDP": "Solde public (% du PIB)", "GGXWDG_NGDP": "Dette publique (% du PIB)"}


# ------------------------------------------------------------------------------------------------------------------
# Données externes
# ------------------------------------------------------------------------------------------------------------------
def fmi(pays=("FRA", "EURO")) -> dict:
    """Projections du FMI (WEO d'octobre 2026, API DataMapper) : {indicateur: {pays: {année: valeur}}}."""
    out = {}
    for i in INDICATEURS_FMI:
        f = telecharger(f"https://www.imf.org/external/datamapper/api/v1/{i}/{'/'.join(pays)}", f"fmi_weo_2026_10_{i}.json")
        v = json.loads(f.read_text())["values"][i]
        out[i] = {p: {int(a): float(x) for a, x in v.get(p, {}).items()} for p in pays}
    return out


def taux_oat_recent() -> tuple[str, float]:
    """Dernier taux mensuel de l'OAT à 10 ans (critère de Maastricht, Eurostat irt_lt_mcby_m)."""
    f = telecharger("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/irt_lt_mcby_m?geo=FR&sinceTimePeriod=2025-01&format=JSON&lang=en",
                    "eurostat_irt_lt_mcby_m_FR_2026_11.json")
    d = json.loads(f.read_text())
    inv = {i: k for k, i in d["dimension"]["time"]["category"]["index"].items()}
    obs = sorted((inv[int(k)], v) for k, v in d["value"].items())
    return obs[-1]


# ------------------------------------------------------------------------------------------------------------------
# Exogènes
# ------------------------------------------------------------------------------------------------------------------
def _taux_moyen(s: pd.Series, a0=2011, a1=2019) -> float:
    return float((s[a1] / s[a0]) ** (1 / (a1 - a0)) - 1)


def hypotheses(mod) -> dict:
    m, men = mod.macro, mod.men
    F = fmi()
    mois, oat = taux_oat_recent()
    import m9_retraites as R
    pens = R.pensions_observees()
    prest_vol = (men.d62 / m.p_c.reindex(men.index).shift(1))
    # prestations hors pensions de droit direct (comptes nationaux − Eurostat SESPROS), en volume
    autres = (men.d62 - pens.masse_droit_direct.reindex(men.index)) / m.p_c.reindex(men.index).shift(1)
    return {"fmi": F, "oat": (mois, oat), "g_conso_publique": _taux_moyen(m.g), "g_autres_prestations": _taux_moyen(autres.dropna()),
            "g_prestations_total_2011_2019": _taux_moyen(prest_vol.dropna()), "g_autres_investissements": 0.01,
            "chomage_structurel": 7.5, "elast_commerce": ELAST_COMMERCE}


def chomage_structurel(t: int, H: dict) -> float:
    """Chômage structurel (v0.7) : 7,5 % jusqu'en 2026 (ancienne hypothèse du projet), puis convergence linéaire vers le
    chômage de long terme de la référence (CHOMAGE_LT = 7 %, hypothèse COR) atteint en 2031. En v0.6, u* restait à 7,5 %
    alors que la référence convergeait vers 7 % : un écart permanent de −0,5 point que les termes de calage compensaient
    (variable endogène artificiellement contrainte, audit phase 3)."""
    u0 = H["chomage_structurel"]
    if t <= 2026:
        return u0
    if t >= 2031:
        return CHOMAGE_LT
    return u0 + (CHOMAGE_LT - u0) * (t - 2026) / 5


# Phase 5 : convention de dépense de la référence « politique inchangée ».
#   "historique" (défaut, versions antérieures) : consommation publique et prestations hors pensions en volume à leur
#     rythme 2011-2019 ;
#   "part_constante" : consommation publique et prestations hors pensions en volume à la croissance du PIB potentiel
#     conventionnel (population active × (1 − u*) × productivité de long terme), donc à part constante du PIB potentiel ;
#     pensions (M9) et allocations chômage (stabilisateur, M8) inchangées.
CONVENTIONS_DEPENSE = ("historique", "part_constante")


def croissance_potentielle_conventionnelle(mod, H, annees) -> dict:
    """Croissance du PIB potentiel conventionnel (hypothèses de la référence, non simulée) : emploi structurel
    (population active × (1 − u*)) × productivité par tête de long terme (PRODUCTIVITE_LT)."""
    import m9_retraites as R
    act = R.ActiviteSeniors()
    out = {}
    for t in annees:
        if t <= FIN_OBSERVE:
            continue
        n1 = act.population_active(t, "actuelle") * (1 - chomage_structurel(t, H) / 100)
        n0 = act.population_active(t - 1, "actuelle") * (1 - chomage_structurel(t - 1, H) / 100)
        out[t] = (n1 / n0) * (1 + PRODUCTIVITE_LT / 100) - 1
    return out


def exogenes(mod, annees, H=None, convention="historique") -> M8.Exogenes:
    """Exogènes observés jusqu'en 2025, projetés ensuite (voir l'en-tête)."""
    assert convention in CONVENTIONS_DEPENSE, convention
    H = H or hypotheses(mod)
    fin = max(annees)
    obs = M8.exogenes_observes(mod, range(mod.B + 1, FIN_OBSERVE + 1))
    m = mod.macro
    ans = list(range(mod.B - 3, fin + 1))
    ze = H["fmi"]["NGDP_RPCH"]["EURO"]
    infl = H["fmi"]["PCPIPCH"]["EURO"]
    def g_ze(t):
        return ze.get(t, ze[max(ze)]) / 100
    def pi_ze(t):
        return infl.get(t, infl[max(infl)]) / 100
    def prol(serie, g):
        s = pd.Series({t: float(serie[t]) for t in ans if t <= FIN_OBSERVE and t in serie.index})
        for t in ans:
            if t > FIN_OBSERVE:
                s[t] = s[t - 1] * (1 + (g(t) if callable(g) else g))
        return s.sort_index()
    pm = obs.prix_import.copy()
    for t in range(FIN_OBSERVE + 1, fin + 1):
        pm.loc[t] = pm.loc[t - 1] * (1 + pi_ze(t))
    import m9_retraites as R
    act = R.ActiviteSeniors()
    pa = {t: float(obs.population_active[t]) for t in ans if t <= FIN_OBSERVE}
    pa_ref = act.population_active(FIN_OBSERVE, "actuelle")
    for t in ans:
        if t > FIN_OBSERVE:
            pa[t] = pa[FIN_OBSERVE] * act.population_active(t, "actuelle") / pa_ref
    if TRAJECTOIRE_OAT == "lot1":
        tr1 = trajectoire_oat_lot1(ans)
        if OAT_LOT1_HISTORIQUE:          # chantier B : années observées (≤ 2025) présentes dans la série (voir l'option)
            tr1 = {**{t: float(m.taux_long[t]) for t in ans if t <= FIN_OBSERVE}, **tr1}
        tl = pd.Series({t: (float(m.taux_long[t]) if t <= FIN_OBSERVE else v) for t, v in tr1.items()})
    else:
        tl = pd.Series({t: (float(m.taux_long[t]) if t <= FIN_OBSERVE else H["oat"][1]) for t in ans})
    if convention == "part_constante":
        gp = croissance_potentielle_conventionnelle(mod, H, ans)
        g_cp = g_pr = (lambda t: gp[t])  # noqa: E731
        if VIEILLISSEMENT_REFERENCE:
            ib = indice_besoins_age(ans)
            w = PART_EDUC_SANTE_CONSO_PUBLIQUE
            g_cp = (lambda t: gp[t] + w * ib.get(t, 0.0))  # noqa: E731
    else:
        g_cp, g_pr = H["g_conso_publique"], H["g_autres_prestations"]
    ex = M8.Exogenes(demande_mondiale=prol(m.ue_m, lambda t: H["elast_commerce"] * g_ze(t)),
                     prix_mondial=prol(m.p_ue_m, pi_ze), prix_import=pm.sort_index(),
                     conso_publique=prol(m.g, g_cp),
                     autres_investissements=prol(obs.autres_investissements, H["g_autres_investissements"]),
                     population_active=pd.Series(pa).sort_index(),
                     chomage_structurel=pd.Series({t: chomage_structurel(t, H) for t in ans}), taux_long=tl,
                     taux_is=pd.Series({t: float(M8.S.taux_is().get(t, 25.83)) for t in ans}),
                     prestations_volume=prol(obs.prestations_volume.dropna(), g_pr),
                     autres_depenses_pib=obs.autres_depenses_pib, fermeture_offre=M8.RHO_DEFAUT)
    if POSTES_2026_PROLONGES:
        ad = obs.autres_depenses_pib.copy()
        for t in ans:
            if t > FIN_OBSERVE:
                ad[t] = float(ad[FIN_OBSERVE])
        ex.autres_depenses_pib = ad.sort_index()
    if TAUX_COURT_OBSERVE:
        ex.taux_court = taux_court_observe_reference(ans)
    return ex


def taux_court_observe_reference(ans) -> pd.Series:
    """Chantier B (option TAUX_COURT_OBSERVE) : Euribor 3 mois observé (Eurostat irt_st_a, zone euro) jusqu'en 2025,
    moyenne des mois observés de 2026, puis dernier mois observé maintenu (même convention que m24, `tc0` « observe »)."""
    import m17_dette as D
    import m23_regimes as G
    moy26, (_mois, dernier) = G._taux_court_observe()
    _lt, st = D.taux_observes()
    return pd.Series({t: (float(st[t]) if t <= FIN_OBSERVE and t in st.index else (moy26 if t == 2026 else dernier))
                      for t in ans}).sort_index()


# ------------------------------------------------------------------------------------------------------------------
# Pensions (démographie, M9)
# ------------------------------------------------------------------------------------------------------------------
def pensions(mod, central, regle="actuelle", pens=None):
    """Masse des pensions de droit direct (M€) et nombre de retraités (milliers) par année, avec les prix et salaires
    simulés par `central` (et observés avant)."""
    import m9_retraites as R
    pens = pens or R.Pensions(R.ActiviteSeniors())
    prix, sal = R.trajectoires_m8(pens, central, mod.macro.p_c[mod.B], mod.B)
    out = {}
    for t in central.index:
        nb, ma = pens.masse(int(t), regle, salaires=sal, prix=prix)
        out[int(t)] = (ma / 1e6, nb / 1e3)
    return out, pens


def ajust_pensions(mod, ex, central, P):
    """Terme `ajust_prestations` qui remplace, après 2025, la part des pensions incluse dans la croissance
    conventionnelle des prestations par la masse de M9 : d62(t) = autres prestations (rythme 2011-2019) + pensions M9."""
    B = mod.B
    pc = lambda t: (float(central.pc[t]) if t in central.index else float(mod.macro.p_c[t]))  # noqa: E731
    vol = ex.prestations_volume
    p0 = P[FIN_OBSERVE][0]
    aj = {}
    for t in central.index:
        t = int(t)
        if t <= FIN_OBSERVE:
            continue
        inclus = p0 * (pc(t - 1) / pc(FIN_OBSERVE - 1)) * float(vol[t]) / float(vol[FIN_OBSERVE])
        aj[t] = P[t][0] - inclus
    return pd.Series(aj)


# ------------------------------------------------------------------------------------------------------------------
# Calage
# ------------------------------------------------------------------------------------------------------------------
CLES_CROISSANCE = ["c", "investissement", "x", "m", "emploi", "prix", "salaire"]
CLES_NIVEAU = ["stocks", "pib_nominal"]   # niveaux (part du PIB de base ; log du PIB nominal), maintenus après 2025


CHOMAGE_LT = 7.0               # chômage de long terme (scénario de référence du COR, stabilisé à 7 % dès 2032)


def taux_epargne_cible(t: int) -> float:
    """Taux d'épargne des ménages de la trajectoire de référence (% du RDB, définition du modèle) : 17,9 % observé en 2025,
    17,3 % en 2027 (hypothèse du projet de loi de finances pour 2027), puis retour progressif vers 15,5 %, entre ce niveau
    et la moyenne d'avant la crise sanitaire (environ 15 %), atteint en 2031 (hypothèse D)."""
    points = {2025: 17.9, 2026: 17.6, 2027: 17.3, 2028: 16.85, 2029: 16.4, 2030: 15.95, 2031: 15.5}
    return points.get(t, 15.5 if t > 2031 else 17.9)


def _cibles(mod, H, fin=2035):
    """Cibles de calage : comptes observés 2023-2025 ; FMI (octobre 2026) pour 2026-2031 : croissance, chômage
    (écart de définition de 2025 entre FMI et Eurostat neutralisé), inflation ; solde public 2026 seulement (les
    projections de solde du FMI incluent des mesures de redressement non encore votées)."""
    m, apu, em = mod.macro, mod.apu, mod.emp
    p = mod.panel.groupby("annee")[["wb", "ns"]].sum()
    w = p.wb / p.ns
    c = {}
    for t in range(mod.B + 1, FIN_OBSERVE + 1):
        c[t] = {"c": m.c[t], "investissement": m.fbcf[t], "x": m.x[t], "m": m.m[t], "emploi": em.emploi[t], "prix": m.p_c[t],
                "salaire": (w[t] if t <= 2024 else None), "recettes": apu.tr[t] / m.pib_cp[t] * 100,
                "depenses": apu.te[t] / m.pib_cp[t] * 100, "dette": apu.dette[t], "pib": m.pib[t], "pib_cp": m.pib_cp[t]}
    F = H["fmi"]
    d_u = F["LUR"]["FRA"][FIN_OBSERVE] - m.chomage[FIN_OBSERVE]
    for a in range(FIN_OBSERVE + 1, FIN_FMI + 1):
        c[a] = {"pib_croissance": F["NGDP_RPCH"]["FRA"][a], "chomage": F["LUR"]["FRA"][a] - d_u,
                "inflation": F["PCPIPCH"]["FRA"][a], "solde": (F["GGXCNL_NGDP"]["FRA"][a] if a == ANNEE_FMI else None)}
    # au-delà : productivité de long terme, chômage convergeant vers CHOMAGE_LT, inflation du FMI de 2031
    import m9_retraites as R
    act = R.ActiviteSeniors()
    for a in range(FIN_FMI + 1, fin + 1):
        u1 = c[a - 1]["chomage"]
        u = u1 + max(-0.3, min(0.3, CHOMAGE_LT - u1))
        g_pa = act.population_active(a, "actuelle") / act.population_active(a - 1, "actuelle") - 1
        g_emp = (1 + g_pa) * (1 - u / 100) / (1 - u1 / 100) - 1
        c[a] = {"pib_croissance": ((1 + g_emp) * (1 + productivite_lt(a) / 100) - 1) * 100, "chomage": u,
                "inflation": F["PCPIPCH"]["FRA"][FIN_FMI], "solde": None}
    return c


# Lot 0 (déc. 2026) : le calage de l'année t ne resimule plus les années antérieures (dont les termes de calage sont
# déjà fixés) ; il reprend l'état de fin de t − 1. Résultat identique à la version complète (contrôle :
# labo/reference/l0_reprise_calage.py), temps de calcul divisé par l'ordre du nombre d'années. False : version complète.
REPRISE_CALAGE = True
# Consolidation C5 (11 déc. 2026, proposition C3-P3) : au-delà des années observées, l'écart de croissance de la
# référence à sa cible (FMI, puis croissance potentielle) est comblé par la FBCF et les exportations (True, convention
# antérieure) ou par la seule FBCF (False) : le commerce extérieur ne sert plus de variable d'ajustement de la référence.
CALAGE_EXPORT_PROJECTION = True

# Lot 1 (déc. 2026) : trajectoire de référence du taux des OAT à 10 ans.
#  - "gel" (v4.0) : dernier taux mensuel observé (4,89 % en octobre 2026), gelé jusqu'en 2047 ; il fige un pic d'écart
#    OAT-Bund (147 pb contre 76 pb en moyenne 2025) et traite 2026 comme si tout l'année avait eu ce taux.
#  - "lot1" : 2026 = moyenne des mois observés ; ensuite Bund = dernier niveau observé (marche aléatoire, pas
#    d'information ouverte sur les anticipations au-delà) + écart OAT-Bund structurel (moyenne 2025) + écart excédentaire
#    du dernier mois qui se résorbe de moitié chaque année [E, L1-05 : ρ annuel des résidus du panel 0,54 ± 0,04 ;
#    écart français mensuel autour de sa moyenne mobile : équivalent annuel 0,42 ; variantes 0,25 et 0,75].
#    La prime liée à l'évolution de la dette et du solde est ajoutée dans la boucle (M24, mode "seuil_estime").
TRAJECTOIRE_OAT = "gel"

# Lot 1 (déc. 2026) : dépenses liées au vieillissement dans la référence « part constante ». La consommation publique
# suit le PIB potentiel (dépense par habitant indexée sur le potentiel par habitant) PLUS l'effet de la structure par
# âge sur les besoins d'éducation et de santé : g_cp = g_pot + w × Δln(N_t / P_t), N = Σ_a c_a pop_a (profils de M29 :
# élève 8 700 €, étudiant 11 500 € × 42 % des 18-24 ans, santé 3 600 € × profil par âge normé), P = population totale,
# w = part de l'éducation et de la santé dans la consommation publique [H ≈ 0,5 : ≈ 375 Md€ sur ≈ 720 Md€ en 2024].
# Les pensions sont déjà endogènes (M9) ; la dépendance n'est pas isolée (incluse dans le profil de santé).
VIEILLISSEMENT_REFERENCE = False
PART_EDUC_SANTE_CONSO_PUBLIQUE = 0.5


def indice_besoins_age(ans) -> dict:
    """Δln(besoins d'éducation et de santé par habitant) dus à la structure par âge (projection Insee centrale)."""
    import m29_migrations as M29
    import m30_population_active as M30
    prof = np.zeros(106)
    for a0, a1, k in M29.SANTE_PROFIL:
        prof[a0:a1] = k * M29.SANTE_MOYENNE * M29._norme_sante()
    educ = np.zeros(106)
    educ[3:18] = M29.COUT_ELEVE
    educ[18:25] = M30.TAUX_ETUDES_18_24 * M29.COUT_ETUDIANT
    def besoin(t):
        p = M30.population_insee(t)
        pop = (np.asarray(p["F"], dtype=float)[:106] + np.asarray(p["M"], dtype=float)[:106])
        return float(((prof + educ)[:len(pop)] * pop).sum() / pop.sum())
    out = {}
    for t in ans:
        if t <= FIN_OBSERVE:
            continue
        out[t] = float(np.log(besoin(t) / besoin(t - 1)))
    return out
PERSISTANCE_ECART_OAT = 0.5

# Chantier B (déc. 2026), options désactivées par défaut (les configurations p6 à p8 restent identiques au bit près) :
#  - OAT_LOT1_HISTORIQUE : erreur de la trajectoire « lot1 » — `trajectoire_oat_lot1` ne renvoie que les années ≥ 2026 ;
#    la série `taux_long` des exogènes commence donc en 2026 et M8 (`ex.taux_long.get(t, ex.taux_long.iloc[-1])`) prend
#    pour 2023-2025 le taux de 2047 (4,17 %) au lieu des taux observés (2,99 / 2,97 / 3,35 %) : émissions 2023-2025 trop
#    chères (coupons fixes jusqu'à 50 ans), taux des crédits et coût du capital faux sur les années calées. True : années
#    ≤ FIN_OBSERVE ajoutées (taux observés, comme dans la trajectoire « gel »).
#  - TAUX_COURT_OBSERVE : taux à 3 mois de la référence observé (≤ 2025), moyenne 2026, puis dernier mois, au lieu de
#    « OAT − écart moyen 2018-2022 (0,76 pt) » sur les années non pilotées par la règle de la BCE (≤ 2026).
#  - POSTES_2026_PROLONGES : les « autres dépenses » (subventions, investissement, autres transferts ; part du PIB)
#    observées s'arrêtent en 2025 ; M8 reprend ensuite la part de l'année de base 2022 (12,65 % du PIB, bouclier
#    tarifaire compris) au lieu de 11,63 % en 2025 (+1,0 pt en 2026), et le terme de calage des dépenses repart de zéro
#    en 2026 (−1,05 pt en 2025) ; le calage des recettes sur le solde du FMI 2026 absorbe les deux (+2,1 pts). Le solde
#    est inchangé mais les recettes et les dépenses de 2026 et après sont surévaluées d'environ 2 points de PIB.
#    True : part de 2025 maintenue et terme de calage des dépenses de 2025 reconduit en 2026.
OAT_LOT1_HISTORIQUE = False
TAUX_COURT_OBSERVE = False
POSTES_2026_PROLONGES = False


def trajectoire_oat_lot1(ans) -> dict:
    import json as _json
    from telechargement import telecharger, jsonstat_dict
    u = ("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/irt_lt_mcby_m?format=JSON&lang=en"
         "&geo=DE&geo=FR&geo=IT&geo=ES&sinceTimePeriod=2024-01")
    s = jsonstat_dict(_json.loads(telecharger(u, "eurostat_irt_lt_mcby_m_panel_2024.json").read_text()))
    fr = {k[-1]: float(v) for k, v in s.items() if k[-2] == "FR" and v is not None}
    de = {k[-1]: float(v) for k, v in s.items() if k[-2] == "DE" and v is not None}
    mois = sorted(set(fr) & set(de))
    dernier = mois[-1]
    ecart25 = float(np.mean([fr[m_] - de[m_] for m_ in mois if m_.startswith("2025")]))
    exces = fr[dernier] - de[dernier] - ecart25
    m26 = [fr[m_] for m_ in mois if m_.startswith("2026")]
    out = {}
    for t in ans:
        if t == 2026:
            out[t] = float(np.mean(m26))
        elif t > 2026:
            out[t] = de[dernier] + ecart25 + exces * PERSISTANCE_ECART_OAT ** (t - 2026)
    return out


def caler(mod, ex, annees, H, iterations=7, journal=print):
    """Termes de calage année par année (toutes les années de `_cibles`). Renvoie une copie de ex et le diagnostic.
    Les termes des recettes et des dépenses restent à leur valeur de 2026 ; les termes en niveau à leur valeur de 2025."""
    ex = copy.deepcopy(ex)
    ex.ancrage = FIN_OBSERVE
    cal = {k: pd.Series(dtype=float) for k in CLES_CROISSANCE + CLES_NIVEAU + ["recettes", "depenses", "dette"]}
    ex.calage = cal
    cibles = _cibles(mod, H, max(annees))
    diag = {}
    etat_prec = None                     # lot 0 : état de fin de l'année t − 1 (reprise de la simulation)
    for t in sorted(cibles):
        if t > max(annees):
            break
        ci = cibles[t]
        for k in cal:
            cal[k][t] = cal[k].get(t - 1, 0.0) if ((t > ANNEE_FMI and k in ("recettes", "depenses")) or (t > FIN_OBSERVE and k in CLES_NIVEAU)
                                                   or (POSTES_2026_PROLONGES and t == ANNEE_FMI and k == "depenses")) else 0.0
        for it in range(iterations + (8 if t <= FIN_OBSERVE else 4)):
            r = mod.simuler(range(mod.B + 1, t + 1), ex, reprise=etat_prec)
            s = r.loc[t]
            if t <= FIN_OBSERVE:
                ec = {"c": np.log(ci["c"] / s.c), "investissement": np.log(ci["investissement"] / s.fbcf), "x": np.log(ci["x"] / s.x),
                      "m": np.log(ci["m"] / s.m), "emploi": np.log(ci["emploi"] / s.emploi), "prix": np.log(ci["prix"] / s.pc)}
                if ci["salaire"] is not None:
                    ec["salaire"] = np.log(ci["salaire"] / s.salaire)
                for k, v in ec.items():
                    cal[k][t] += 0.9 * v
                cal["stocks"][t] += 0.6 * (ci["pib"] / s.pib - 1)
                cal["pib_nominal"][t] += 0.9 * np.log(ci["pib_cp"] / s.pib_nominal)
                pibn = s.pib_nominal
                cal["recettes"][t] += ci["recettes"] - s.recettes / pibn * 100
                cal["depenses"][t] += ci["depenses"] - s.depenses / pibn * 100
                cal["dette"][t] += ci["dette"] - s.dette
            else:
                d = ci["pib_croissance"] - (s.pib / r.pib[t - 1] - 1) * 100
                # Audit de novembre 2026 : la consommation suit une cible de taux d'épargne (TAUX_EPARGNE_CIBLE) ; l'écart de
                # croissance est comblé par l'investissement et les parts de marché à l'exportation. Auparavant, l'écart était
                # comblé par la consommation et l'investissement, ce qui faisait tomber le taux d'épargne de 17,9 % (2025) à
                # 11 % (2032), sans fondement.
                cal["c"][t] += 0.8 * (s.taux_epargne - taux_epargne_cible(t)) / 100
                if CALAGE_EXPORT_PROJECTION:
                    cal["investissement"][t] += 1.6 * d / 100
                    cal["x"][t] += 1.6 * d / 100
                else:                                    # consolidation C5 : les exportations restent à leur équation
                    cal["investissement"][t] += 2.4 * d / 100    # [H] même vitesse de rattrapage, portée par la seule FBCF
                cal["emploi"][t] += 0.8 * (s.chomage - ci["chomage"]) / 100
                inf = (s.pc / r.pc[t - 1] - 1) * 100
                cal["prix"][t] += 0.8 * (ci["inflation"] - inf) / 100
                if ci["solde"] is not None:
                    cal["recettes"][t] += 0.8 * (ci["solde"] - s.solde_pib)
        pts = {t: None}
        r = mod.simuler(range(mod.B + 1, t + 1), ex, reprise=etat_prec, points=pts)
        etat_prec = pts[t] if REPRISE_CALAGE else None
        s = r.loc[t]
        p1 = r.pib[t - 1] if t - 1 in r.index else mod.macro.pib[t - 1]
        c1 = r.pc[t - 1] if t - 1 in r.index else mod.macro.p_c[t - 1]
        diag[t] = {"croissance": float((s.pib / p1 - 1) * 100), "chomage": float(s.chomage),
                   "inflation": float((s.pc / c1 - 1) * 100), "solde_pib": float(s.solde_pib), "dette_pib": float(s.dette_pib)}
        journal(f"calage {t} : " + ", ".join(f"{k} {v:.2f}" for k, v in diag[t].items()))
    return ex, diag


_CACHE = {}


def empreinte_parametres(mod, ex=None, H=None) -> dict:
    """Phase 5 : empreintes (sha1) de tout ce dont dépend la calibration de la référence, au-delà des sorties :
      - coefficients estimés de toutes les équations du modèle (M7 et remplacements M18, M19) ;
      - constantes du module de référence (horizons, productivité, chômage de long terme, élasticité du commerce) et
        paramètres globaux de M8 (Okun, pente des prix, durée de vie de la dette, part du capital, σ) ;
      - cibles de calage (comptes observés 2023-2025, FMI, hypothèses de long terme) ;
      - exogènes calibrées (termes de calage, potentiel de référence, pensions), si `ex` est fourni."""
    import hashlib
    import pickle
    import m7_equations as _E

    def h(obj):
        return hashlib.sha1(pickle.dumps(obj)).hexdigest()[:16]

    def arrondi(x):
        if isinstance(x, (pd.Series, pd.DataFrame)):
            return np.round(x.astype(float).values, 10).tolist() if np.issubdtype(np.asarray(x.values).dtype, np.number) else repr(x)
        if isinstance(x, dict):
            return {k: arrondi(v) for k, v in sorted(x.items(), key=lambda kv: str(kv[0]))}
        if isinstance(x, (float, np.floating)):
            return round(float(x), 10)
        return x
    coef = {k: arrondi(getattr(getattr(v, "res", None), "params", pd.Series(dtype=float))) for k, v in sorted(mod.eq.items())}
    const = {k: globals()[k] for k in ("FIN_OBSERVE", "ANNEE_FMI", "FIN_FMI", "PRODUCTIVITE_LT", "CHOMAGE_LT", "ELAST_COMMERCE",
                                      "CONVERGENCE_PRODUCTIVITE", "PRODUCTIVITE_COMPOSITION") if k in globals()}
    glob = {k: getattr(M8, k) for k in ("OKUN", "KAPPA_PRIX", "DUREE_VIE_DETTE", "ALPHA_K", "RHO_DEFAUT") if hasattr(M8, k)}
    glob["SIGMA_TRAVAIL"] = _E.SIGMA_TRAVAIL
    out = {"coefficients": h(coef), "constantes": h(arrondi({**const, **glob}))}
    if H is not None:
        out["cibles"] = h(arrondi(_cibles(mod, H, FIN_FMI + 4)))
    if ex is not None:
        champs = {k: arrondi(v) for k, v in vars(ex).items() if k not in ("regime_hook",) and not callable(v)}
        out["exogenes_calibrees"] = h(champs)
    return out


def compte_reference(mod, annees, journal=print, convention="historique"):
    """Exogènes de référence calés (avec pensions M9) et trajectoire. Mis en cache par (base, horizon), en mémoire et
    sur disque (outputs/compte_reference_<base>_<horizon>.pkl), invalidé si le code de ce module ou de M8 change."""
    import hashlib
    import pickle
    import json as _json
    import m7_equations as _E
    # refonte v2 : les interrupteurs ajoutés après la v1.2 n'entrent dans la clé que s'ils quittent leur valeur par défaut
    # (la calibration de la référence v1.2 reste réutilisable ; ils ne modifient pas la trajectoire de référence)
    # « marche_travail » n'agit qu'à travers des mesures (coin, SMIC) : la référence est identique quelle que soit sa valeur
    # (vérifié par tests/test_refonte_v2.py) ; il n'entre donc jamais dans la clé.
    spec_cle = {k: v for k, v in getattr(M8, "SPEC", {}).items() if k not in M8.SPEC_DEFAUTS_V2}
    spec_txt = _json.dumps(spec_cle, sort_keys=True) + f"|sigma={_E.SIGMA_TRAVAIL}"
    if _E.PHILLIPS != _E.PHILLIPS_V12:                   # refonte v2 (p5) : pente de la courbe de salaire recalibrée
        spec_txt += f"|phillips={_E.PHILLIPS}"   # v0.9 : la spécification fait partie de la clé
    if convention != "historique":                       # phase 5 : la convention fait partie de la clé
        spec_txt += f"|depense={convention}"
    # consolidation C (11 déc. 2026) : options de M8 hors clé par défaut, ajoutées seulement quand elles sont actives ;
    # les mécanismes (modules m40-m42) entrent avec l'empreinte de leur code source
    for _k in ("interets_detenteurs", "phi_borne_haute", "mecanismes", "travail_regle"):
        if M8.SPEC.get(_k) != M8.SPEC_DEFAUTS_V2.get(_k):
            spec_txt += f"|{_k}={M8.SPEC.get(_k)}"
    if M8.SPEC.get("mecanismes"):
        import hashlib as _hl, pathlib as _pl
        _src = _pl.Path(__file__).parent
        _fic = {"commerce": "m40_commerce.py", "travail": "m41_travail.py", "finance": "m42_finance.py"}
        _fs = sorted({_fic[n.split("_")[0]] for n in M8.SPEC["mecanismes"] if n.split("_")[0] in _fic})
        spec_txt += "|code_mecanismes=" + _hl.sha256(b"".join((_src / f).read_bytes() for f in _fs)).hexdigest()[:12]
        if any(n.startswith("commerce") for n in M8.SPEC["mecanismes"]):   # D6 : paramètres de m40 hors défaut
            import m40_commerce as _M40
            _dif = {k: v for k, v in _M40.PARAMS.items() if _M40.PARAMS_DEFAUT.get(k) != v}
            if _dif:
                spec_txt += "|m40=" + _json.dumps(_dif, sort_keys=True)
    if not CALAGE_EXPORT_PROJECTION:                     # consolidation C5
        spec_txt += "|calage_x_projection=non"
    if TRAJECTOIRE_OAT != "gel":                         # lot 1 : trajectoire de référence des taux
        spec_txt += f"|oat={TRAJECTOIRE_OAT}|persistance={PERSISTANCE_ECART_OAT}"
    if VIEILLISSEMENT_REFERENCE:
        spec_txt += f"|vieillissement={PART_EDUC_SANTE_CONSO_PUBLIQUE}"
    if OAT_LOT1_HISTORIQUE:                              # chantier B : options désactivées par défaut
        spec_txt += "|oat_historique"
    if TAUX_COURT_OBSERVE:
        spec_txt += "|taux_court_observe"
    if POSTES_2026_PROLONGES:
        spec_txt += "|postes_2026"
    import m9_retraites as _R9
    if _R9.PART_REGIMES_POINTS:
        spec_txt += f"|points={_R9.PART_REGIMES_POINTS}"
    opts_p = {k: getattr(_R9, k) for k in ("PRIX_OBSERVES_REFERENCE", "LIQUIDATION_AOD_INTEGRALE", "LISSAGE_GENERATION",
                                            "ANNEE_DEBUT_POINTS", "PHASE_25_ANS", "REGLES_AGIRC_ARRCO_COR")
              if getattr(_R9, k, None) not in (False, None)}
    if opts_p:                                           # chantier P (L1-09) : options désactivées par défaut
        spec_txt += "|pensions_P=" + _json.dumps(opts_p, sort_keys=True)
    if ELAST_COMMERCE not in (1.5, 2.46):
        # L5-03 (13 déc. 2026) : l'élasticité de la demande adressée n'entrait pas dans la clé : une variante reprenait la
        # référence en cache d'une autre valeur. Ajoutée hors des deux valeurs historiques (clés existantes inchangées ;
        # pE2 et suivantes, à 2,46, ont été calées avec m40 hors défaut, donc sous une clé distincte de pE1 à 1,5)
        spec_txt += f"|elast_commerce={ELAST_COMMERCE}"
    if PRODUCTIVITE_LT != 0.7:                           # référence alternative (13 déc. 2026) : hors clé auparavant
        spec_txt += f"|productivite_lt={PRODUCTIVITE_LT}"
    cle = (mod.B, max(annees), spec_txt)
    if cle in _CACHE:
        return _CACHE[cle]
    emp = hashlib.sha1((pathlib.Path(__file__).read_bytes() + (RACINE / "src" / "m8_modele.py").read_bytes() + spec_txt.encode())).hexdigest()[:12]
    f = RACINE / "outputs" / f"compte_reference_{mod.B}_{max(annees)}_{hashlib.sha1(spec_txt.encode()).hexdigest()[:8]}.pkl"
    if f.exists():
        d = pickle.loads(f.read_bytes())
        if d.get("empreinte") == emp:
            d["trajectoire"] = mod.simuler(annees, d["exogenes"])
            _CACHE[cle] = d
            return d
        # phase 5 : revalidation par resimulation. Si le code a changé mais que la trajectoire de référence resimulée avec
        # les exogènes calibrées est identique (écart relatif < 1e-9 sur toutes les colonnes communes) à la trajectoire de
        # contrôle enregistrée, la calibration reste valide : elle est conservée (nouvelle empreinte), sans recalibrer.
        if "trajectoire_controle" in d:
            # 1. paramètres : coefficients estimés, constantes, cibles de calage et exogènes calibrées identiques
            ep_ok, ep_detail = True, {}
            if "empreinte_parametres" in d:
                ep = empreinte_parametres(mod, d["exogenes"], d.get("hypotheses"))
                ep_detail = {k: (ep.get(k) == v) for k, v in d["empreinte_parametres"].items()}
                ep_ok = all(ep_detail.values())
            # 2. sorties : toutes les colonnes numériques de la trajectoire (≈ 70 séries, 25 ans)
            tr = mod.simuler(annees, d["exogenes"])
            ctl = d["trajectoire_controle"]
            cols = [c for c in ctl.columns if c in tr.columns and np.issubdtype(ctl[c].dtype, np.number)]
            ecart = max(float(((tr[c] - ctl[c]).abs() / max(float(ctl[c].abs().max()), 1e-12)).max()) for c in cols)
            if not ep_ok:
                journal(f"revalidation refusée : paramètres modifiés {[k for k, v in ep_detail.items() if not v]}")
            if ecart < 1e-9 and ep_ok:
                journal(f"référence revalidée par resimulation (écart relatif maximal {ecart:.1e}) : pas de recalibration")
                d["empreinte"], d["trajectoire"], d["revalidation"] = emp, tr, {"ecart_trajectoire": ecart, "colonnes": len(cols),
                                                                                "parametres": ep_detail or "empreinte absente (fichier antérieur)"}
                f.write_bytes(pickle.dumps({k: v for k, v in d.items() if k != "trajectoire"}))
                _CACHE[cle] = d
                return d
            journal(f"revalidation impossible (écart relatif {ecart:.1e}) : recalibration")
    H = hypotheses(mod)
    ex = exogenes(mod, annees, H, convention=convention)
    central = mod.simuler(annees, ex)
    pens = None
    for passe in range(2):
        P, pens = pensions(mod, central, pens=pens)
        ex.ajust_prestations = ajust_pensions(mod, ex, central, P)
        ex, diag = caler(mod, ex, annees, H, journal=journal)
        central = mod.simuler(annees, ex)
    P, _ = pensions(mod, central, pens=pens)
    # v0.7 : productivité globale des facteurs implicite de la référence (bloc d'offre). L'écart de production de la
    # référence est, par construction, −OKUN × (u − u*) ; les variantes se mesurent ensuite à ce potentiel.
    ex.lpgf = central["lpgf_implicite"].copy()
    ex.fermeture_mode = "production"
    central = mod.simuler(annees, ex)
    ex.lpot_ref = np.log(central["pib_potentiel"]).copy()   # potentiel de référence (anticipation des chocs d'offre)
    ex.lk_ref = np.log(central["capital_marchand"]).copy()  # capital et PIB de référence (emploi de long terme)
    ex.ly_ref = np.log(central["pib"]).copy()
    central = mod.simuler(annees, ex)
    d = {"exogenes": ex, "trajectoire": central, "pensions": P, "hypotheses": H, "diagnostic": diag, "empreinte": emp,
         "trajectoire_controle": central.copy(), "empreinte_parametres": empreinte_parametres(mod, ex, H)}
    f.parent.mkdir(exist_ok=True)
    f.write_bytes(pickle.dumps({k: v for k, v in d.items() if k != "trajectoire"}))
    _CACHE[cle] = d
    return d


# ------------------------------------------------------------------------------------------------------------------
# Variantes de la trajectoire de référence (version 1.1)
# ------------------------------------------------------------------------------------------------------------------
VARIANTES_REFERENCE = {
    "inchangee": "Politique inchangée, OAT à 10 ans au dernier niveau observé",
    "oat_bas": "Politique inchangée, OAT à 10 ans 1 point plus bas à partir de 2027",
    "oat_haut": "Politique inchangée, OAT à 10 ans 1 point plus haut à partir de 2027",
    "redressement": "Redressement d'ampleur FMI : effort ex ante égal à l'écart entre le solde projeté par le FMI et "
                    "celui de la trajectoire inchangée (2027-2031, puis maintenu), moitié par la consommation publique, "
                    "moitié par les impôts des ménages ; l'activité et les recettes réagissent à ce redressement",
}


def exogenes_variante(mod, annees, nom, journal=print):
    """Exogènes de la trajectoire de référence `nom` (voir VARIANTES_REFERENCE), dérivés de la trajectoire inchangée."""
    R = compte_reference(mod, annees, journal=journal)
    ex = copy.deepcopy(R["exogenes"])
    if nom == "inchangee":
        return ex
    if nom in ("oat_bas", "oat_haut"):
        d = -1.0 if nom == "oat_bas" else 1.0
        ex.taux_long = pd.Series({t: v + (d if t >= ANNEE_FMI + 1 else 0.0) for t, v in ex.taux_long.items()})
        return ex
    if nom == "redressement":
        import hashlib
        import pickle
        f = RACINE / "outputs" / f"reference_redressement_{mod.B}_{max(annees)}.pkl"
        emp = R["empreinte"]
        if f.exists():
            d = pickle.loads(f.read_bytes())
            if d.get("empreinte") == emp:
                return d["exogenes"]
        F = R["hypotheses"]["fmi"]["GGXCNL_NGDP"]["FRA"]
        g0 = ex.conso_publique.copy()
        part_g = float(mod.macro.g_cp[FIN_OBSERVE] / mod.macro.pib_cp[FIN_OBSERVE]) if "g_cp" in mod.macro else 0.235
        effort = {t: 0.0 for t in annees}
        ex.niveaux = {"impots_menages_pib": pd.Series({t: 0.0 for t in annees})}
        def appliquer(t):
            ex.niveaux["impots_menages_pib"][t] = effort[t] / 2
            ex.conso_publique[t] = g0[t] * (1 - effort[t] / 2 / 100 / part_g)
        ref_s = R["trajectoire"].solde_pib
        for t in sorted(annees):
            if t <= ANNEE_FMI:
                continue
            # effort ex ante : écart entre le solde projeté par le FMI et celui de la trajectoire inchangée
            effort[t] = max(0.0, F[t] - float(ref_s[t])) if t <= FIN_FMI else effort[t - 1]
            appliquer(t)
            journal(f"redressement {t} : effort ex ante {effort[t]:.2f} pt de PIB")
        f.write_bytes(pickle.dumps({"exogenes": ex, "empreinte": emp, "effort": effort}))
        return ex
    raise ValueError(nom)
