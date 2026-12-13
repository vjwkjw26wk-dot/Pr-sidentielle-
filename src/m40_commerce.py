"""Consolidation C, chantier C3 (11 déc. 2026) — mécanisme « commerce_v1 » : commerce extérieur et compétitivité.

Un mécanisme corrige ou remplace des équations du cœur M8 par des crochets (m8_modele._crochet) :
    f(valeur_par_defaut, ctx) -> nouvelle valeur
ctx = variables locales de M8 au point d'appel (lecture seule, sauf les dictionnaires d'état A, H, niv, etat et ctx["self"]).
Activation : M8.SPEC["mecanismes"] = ("commerce_v1", ...) (configuration pC3 de m23_regimes). Sans activation, le cœur est
inchangé (aucun crochet n'est appelé). Rapport : labo/fiches/C3/RAPPORT.md ; estimations : labo/fiches/C3/c3_estimation.py.

Décision de Jean (10 déc. 2026) : le commerce extérieur est déterminé par les exportations, les importations, la demande
mondiale, les prix relatifs, la compétitivité et les dépendances sectorielles ; il ne sert pas de variable d'ajustement.

1. Exportations (crochet dX) — correction d'erreur en niveau (parts de marché), au lieu de la forme en différences de M7 :
     Δln X_t = a_x + β_x Δln DM_t + γ_x Δln RP_t + λ_x [ln X − ln DM − η_x ln RP]_{t−1} + c_x h(t) + calage_x
   RP = px / pw (prix des exportations / prix des importations de l'UE, en euros), DM = importations de l'UE en volume.
   Élasticité de long terme à la demande mondiale = 1 (croissance équilibrée : parts de marché stables à prix relatifs et
   tendance donnés) [L : Mésange 2017, FR-BDF 2019]. Le terme de rappel passe par `ecm` du cœur (ancrage : l'écart à
   l'équilibre constaté fin 2025 est traité comme durable, convention de toutes les équations à correction d'erreur de M8).
2. Importations (crochet dM) — correction d'erreur avec élasticité de long terme unitaire à la demande pondérée D
   (contenus en importations par emploi final, M7.CONTENU_IMPORT, TES 2019) au lieu de κ = 1,37 :
     Δln M_t = a_m + β_m Δln D_t + ε_m Δln(pm/p)_t + λ_m [ln M − ln D − η_m ln(pm/p)]_{t−1} + c_m h(t) + calage_m + μ Δgap
   La tendance de pénétration (et celle des parts de marché à l'export) n'est plus extrapolée linéairement : au-delà de
   la dernière année observée T0, le temps effectif h(t) = (T0 − 2010) + Σ_{k=1..t−T0} δ^k, δ = 0,5^(1/demi-vie) [H] :
   la vitesse de pénétration décroît géométriquement (demi-vie 10 ans) — cumul borné à τ δ/(1 − δ).

Paramètres (PARAMS) : valeur, étiquette, source dans PARAMS_DOC. Tous les nombres estimés viennent de
labo/fiches/C3/resultats/c3_estimation.json (comptes nationaux annuels Insee base 2020, m7_series.macro).
"""
import numpy as np
import m8_modele as M8

# ------------------------------------------------------------------------------------------------------- paramètres
PARAMS = {
    # exportations
    "x_eta": -0.73,      # élasticité-prix de long terme (parts de marché / prix relatif à l'export)
    "x_lambda": -0.25,   # vitesse de rappel annuelle
    "x_const": -0.493086, "x_beta": 0.827991, "x_gamma": -0.387341, "x_coef_t": -0.003594,
    # importations
    "m_eta": -0.35,      # élasticité-prix de long terme (pm / prix du PIB)
    "m_lambda": -0.175508, "m_const": 0.040136, "m_beta": 1.475169, "m_eps": -0.140158, "m_coef_t": 0.002368,
    # tendances (pénétration des importations, parts de marché à l'export) au-delà de la dernière année observée
    "demi_vie_tendance": 10.0,   # années ; None = tendance linéaire prolongée (comportement à éviter, variante)
    "annee_fin_observee": 2025,  # T0 si l'ancrage des exogènes n'est pas défini
    # D6 (11 déc. 2026) : tendances de long terme retenues en projection (%/an, avant amortissement) ; None = tendances
    # estimées ci-dessus (−1,44 %/an pour les parts de marché, +1,35 %/an pour la pénétration des importations)
    "x_tendance_projection": None,
    "m_tendance_projection": None,
    # audit commerce (13 déc. 2026) : la constante et les coefficients de court terme sont estimés CONDITIONNELLEMENT à
    # η (x_eta, m_eta). Changer η sans réestimer déplace l'équilibre de long terme de Δη × (prix relatif en niveau) :
    # saut de niveau artificiel. True : le terme de rappel est ré-ancré pour que le déséquilibre de l'année
    # annee_fin_observee soit celui du modèle estimé (seule la réaction aux variations ultérieures des prix change).
    "ancrage_elasticites": False,
}
PARAMS_DEFAUT = dict(PARAMS)
PARAMS_DOC = {
    "x_eta": "[L] Mésange 2017 (élasticité-prix LT des exportations ≈ 0,73, valeur du registre du dépôt m23/Z2, non "
             "revérifiée sur le document source) ; non identifiée sur données annuelles 1997-2019 (λ non significatif, "
             "c3_estimation X1-X7) ; fourchette [−0,56 (E, forme en différences) ; −1,27 (L, FR-BDF 2019, tab. 4.6.20)]",
    "x_lambda": "[H] non identifiée en annuel (t < 1,5) ; −0,19 (t = −1,5) forme libre 1997-2019 ; FR-BDF −0,15 par "
                "trimestre ≈ −0,48 par an ; fourchette [−0,15 ; −0,48]",
    "x_const/x_beta/x_gamma/x_coef_t": "[E conditionnel à λ, η] MCO 1997-2019 (n = 23, σ = 0,020) : β = 0,83 (0,09), "
                                       "γ = −0,39 (0,18), tendance LT des parts de marché −1,44 %/an (0,05/λ)",
    "m_eta": "[L] Mésange 2017 −0,35 (registre m23) ; estimation κ = 1, 1983-2019 : −0,27 (0,14) mais résidu de long "
             "terme non stationnaire (ADF −0,8) : estimation jugée non concluante ; fourchette [−0,16 (E, M7) ; −1,11 "
             "(L, FR-BDF 2019, importations hors énergie, tab. 4.6.21)]",
    "m_lambda/m_const/m_beta/m_eps/m_coef_t": "[E conditionnel à κ = 1, η = −0,35] MCO 1983-2019 (n = 37, σ = 0,011) : "
                                               "λ = −0,18 (t = −2,8), β = 1,48, ε = −0,14, τ = 1,35 %/an",
    "demi_vie_tendance": "[H] la pénétration (M/D en volume) a ralenti : +2,3 %/an 1983-2000, +1,2 %/an 2000-2019, "
                         "−0,3 %/an 2019-2024 [D, Insee] ; fourchette [5 ; 20] ans ; None = extrapolation linéaire",
}


def _delta():
    dv = PARAMS["demi_vie_tendance"]
    return None if dv is None else 0.5 ** (1.0 / dv)


def temps_effectif(t, t0):
    """h(t) : temps de la tendance (base 2010), amorti géométriquement au-delà de t0 (dernière année observée) [H]."""
    if t <= t0:
        return float(t - 2010)
    d = _delta()
    if d is None:
        return float(t - 2010)
    n = t - t0
    return float(t0 - 2010) + d * (1 - d ** n) / (1 - d)


def _terme_tendance(coef, lam, cle, t, t0):
    """coef · h(t) ; au-delà de t0, pente remplacée par −λ · tendance de projection si PARAMS[cle] est défini (D6)."""
    h = temps_effectif(t, t0)
    cible = PARAMS.get(cle)
    if cible is None or t <= t0:
        return coef * h
    return coef * float(t0 - 2010) + (-lam * cible / 100) * (h - float(t0 - 2010))


def _t0(ex):
    a = getattr(ex, "ancrage", None)
    return a if a is not None else PARAMS["annee_fin_observee"]


# ---------------------------------------------------------------------------------------------------------- crochets
def exportations(dX, ctx):
    """Remplace Δln X (forme en différences de M7) par la forme à correction d'erreur (parts de marché)."""
    P = PARAMS
    t, ex, A, px = ctx["t"], ctx["ex"], ctx["A"], ctx["px"]
    dm, dm1 = float(ex.demande_mondiale[t]), float(ex.demande_mondiale[t - 1])
    pw, pw1 = float(ex.prix_mondial[t]), float(ex.prix_mondial[t - 1])
    lrp, lrp1 = np.log(px / pw), np.log(A["px"][t - 1] / pw1)
    e1 = np.log(A["X"][t - 1]) - np.log(dm1) - P["x_eta"] * lrp1
    if P.get("ancrage_elasticites"):
        t0 = _t0(ex)
        if t - 1 == t0:
            A["_m40_ancre_x"] = lrp1
        if "_m40_ancre_x" in A:
            e1 += (P["x_eta"] - PARAMS_DEFAUT["x_eta"]) * A["_m40_ancre_x"]
    return (P["x_const"] + P["x_beta"] * np.log(dm / dm1) + P["x_gamma"] * (lrp - lrp1)
            + ctx["ecm"]("x_c3", P["x_lambda"] * e1) + _terme_tendance(P["x_coef_t"], P["x_lambda"], "x_tendance_projection", t, _t0(ex))
            + M8._cal(ex, "x", t))


def importations(dM, ctx):
    """Remplace Δln M (κ = 1,37, tendance linéaire) par la forme κ = 1, η_m = −0,35, tendance amortie."""
    P = PARAMS
    t, ex, A, D = ctx["t"], ctx["ex"], ctx["A"], ctx["D"]
    lprel, lprel1 = ctx["lprel"], ctx["lprel1"]
    e1 = np.log(A["M"][t - 1]) - np.log(A["D"][t - 1]) - P["m_eta"] * lprel1
    if P.get("ancrage_elasticites"):
        t0 = _t0(ex)
        if t - 1 == t0:
            A["_m40_ancre_m"] = lprel1
        if "_m40_ancre_m" in A:
            e1 += (P["m_eta"] - PARAMS_DEFAUT["m_eta"]) * A["_m40_ancre_m"]
    gap_hist = ctx["gap_hist"]
    return (P["m_const"] + P["m_beta"] * np.log(D / A["D"][t - 1]) + P["m_eps"] * (lprel - lprel1)
            + ctx["ecm"]("m_c3", P["m_lambda"] * e1) + _terme_tendance(P["m_coef_t"], P["m_lambda"], "m_tendance_projection", t, _t0(ex))
            + M8._cal(ex, "m", t)
            + ctx["mu_imp"] * (gap_hist[t - 1] - gap_hist.get(t - 2, gap_hist[t - 1])))


CROCHETS = {"dX": exportations, "dM": importations}

M8.MECANISMES["commerce_v1"] = CROCHETS


# ------------------------------------------------------------------------------------- équations hors cœur (contrôle)
def simuler_equations(d, debut, fin, params=None):
    """Rétrosimulation dynamique des deux équations hors du cœur (demande, prix et demande mondiale observés ; X et M
    retardés simulés), sans ancrage ni amortissement (années observées). d : DataFrame de c3_estimation.donnees()."""
    P = dict(PARAMS, **(params or {}))
    lx, lm = {debut - 1: d.lx[debut - 1]}, {debut - 1: d.lm[debut - 1]}
    for t in range(debut, fin + 1):
        e = lx[t - 1] - d.ldm_ue[t - 1] - P["x_eta"] * d.lrp_ue[t - 1]
        lx[t] = lx[t - 1] + (P["x_const"] + P["x_beta"] * (d.ldm_ue[t] - d.ldm_ue[t - 1]) + P["x_gamma"] * (d.lrp_ue[t] - d.lrp_ue[t - 1])
                             + P["x_lambda"] * e + P["x_coef_t"] * (t - 2010))
        em = lm[t - 1] - d.ld[t - 1] - P["m_eta"] * d.lpm[t - 1]
        lm[t] = lm[t - 1] + (P["m_const"] + P["m_beta"] * (d.ld[t] - d.ld[t - 1]) + P["m_eps"] * (d.lpm[t] - d.lpm[t - 1])
                             + P["m_lambda"] * em + P["m_coef_t"] * (t - 2010))
    return lx, lm
