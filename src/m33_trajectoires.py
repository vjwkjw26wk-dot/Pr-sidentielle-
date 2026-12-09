"""M33 — Trajectoires professionnelles et revenus individuels (moteur macro-micro dynamique, version 0.1).

Chaque année, pour les personnes de 15 à 74 ans non retraitées, un statut parmi E (emploi), U (chômage), I (autre
inactivité) est tiré à partir du statut de l'année précédente ; les personnes qui quittent l'activité au-delà de
l'âge d'ouverture des droits (moins deux ans de départs anticipés) liquident leur pension (R, état absorbant).

1. Probabilités de transition de base : matrice trimestrielle E/U/I par sexe de l'enquête Emploi (Eurostat
   lfsi_long_q, France, données CVS, moyenne 2015-2019 et 2022-2025, hors années de crise sanitaire), portée à l'année
   (puissance 4). Ces flux comptent des transitions « parasites » (erreurs de classement) : la persistance individuelle
   est donc sous-estimée, ce qui est sans effet sur les effectifs (alignés) mais réduit la durée des épisodes. [E/L]
2. Alignement (méthode du décalage logit, comme dans les modèles de microsimulation dynamique Destinie et LIAM2) :
   dans chaque cellule sexe × groupe d'âge, les probabilités sont multipliées par exp(α_E), exp(α_U) de sorte que les
   effectifs attendus d'emploi et de chômage égalent les cibles. Cibles :
   - actifs par cellule = population de la cellule × taux d'activité de base de l'échantillon × évolution du taux
     d'activité par âge de M30/M9 sous la règle de retraite du monde (avec la transmission 0,6 de M31), puis mise à
     l'échelle pour que le total suive la population active du modèle macroéconomique du monde ;
   - chômeurs = actifs × (taux de chômage macroéconomique + écart, constant, entre le chômage déclaré du recensement
     et le chômage BIT de l'année de base) × risque relatif de la cellule (structure de l'échantillon de base) : les
     variations du nombre de chômeurs suivent celles de la macro.
   L'alignement garantit la cohérence avec les agrégats ; il ne constitue pas une validation.
3. Revenus d'activité : les salaires des personnes restées en emploi progressent selon la pente du profil transversal
   salaire-âge de l'échantillon de base (log du salaire moyen par âge, lissé) et un aléa individuel ; ceux des entrants en
   emploi valent 75 % du salaire moyen de leur cellule (M16) ; la masse salariale par personne en emploi est ensuite
   alignée sur le salaire moyen par tête du modèle macroéconomique (écart du monde compris).
4. Revenus des chômeurs (allocations et revenus d'activité de l'année) : 64 % du dernier salaire la première année,
   50 % ensuite (calé sur l'année de base ; L : Unédic pour la décroissance). Comme dans la microsimulation statique,
   ils sont comptés avec les salaires imposables (cases 1AP).
5. Pensions : liquidation à 72 % du dernier salaire de référence revalorisé [L : DREES, taux de remplacement net
   médian ≈ 75 % pour la génération 1950] ; personnes sans salaire de référence : 70 % du minimum vieillesse [H].
   Les pensions en cours sont revalorisées sur les prix ; la masse des pensions est ensuite alignée sur la croissance
   de la masse des pensions du modèle macroéconomique du monde (programmes de revalorisation compris).
6. Revenus du patrimoine et des indépendants (revenu fiscal de référence − salaires − pensions) : indexés sur les
   revenus de la propriété et l'excédent brut des ménages du modèle macroéconomique.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from m32_population_dynamique import uniforme

ETATS = ("E", "U", "I")
GROUPES_ACT = [(15, 19), (20, 24), (25, 29), (30, 34), (35, 39), (40, 44), (45, 49), (50, 54), (55, 59), (60, 61),
               (62, 63), (64, 64), (65, 66), (67, 69), (70, 74)]
SALAIRE_EMBAUCHE = 0.85         # relatif au salaire moyen de la cellule sexe × âge [L : écart des salaires d embauche aux salaires de même âge, Insee]
TAUX_ARE = 0.57
PART_INDEMNISEE = {1: 0.60, 2: 0.25}
TAUX_REMPLACEMENT = 0.72
ASPA_2024 = 1_012.02 * 12          # minimum vieillesse, personne seule (2024)
SIGMA_SALAIRE = 0.05                # aléa annuel permanent du salaire des personnes restées en emploi [H : variance des chocs permanents ≈ 0,0025 par an, bas de la fourchette de la littérature]
PERSISTANCE_EMPLOI = 0.95
# Revenu de remplacement d'un chômeur (allocations et revenus d'activité de l'année, comptés comme salaires imposables
# dans la microsimulation statique) en part du dernier salaire annuel : 1re année 0,64, ensuite 0,40. Calé pour que la
# masse des revenus des chômeurs reste proche de celle de l'année de base (revenu moyen des chômeurs du recensement ≈
# 0,64 du salaire moyen) avec une baisse de la part indemnisée avec l'ancienneté (0,50 ensuite) [calibré ; L : Unédic pour le sens].
REMPLACEMENT_CHOMAGE = {1: 0.64, 2: 0.50}


def profil_age_salaire(age) -> np.ndarray:
    """Croissance réelle annuelle du salaire liée à l'âge (hors croissance générale)."""
    a = np.asarray(age, dtype=float)
    return np.clip(0.045 - 0.0012 * (a - 20), -0.005, 0.045)


def matrice_annuelle() -> dict:
    """Matrices annuelles E/U/I par sexe (probabilités, lignes = état d'origine)."""
    from telechargement import eurostat
    d = eurostat("lfsi_long_q", {"geo": "FR", "s_adj": "SA", "unit": ["PC_EMP", "PC_UNE", "PC_INAC"], "sex": ["F", "M"],
                                 "sinceTimePeriod": "2010-Q1"}, nom="eurostat_lfsi_long_q_FR.json")
    s = pd.Series(d)
    s.index = pd.MultiIndex.from_tuples(s.index, names=["unit", "w", "sex", "time"])
    s = s.reset_index(name="v")
    s["an"] = s.time.str[:4].astype(int)
    unite = {"EMP": "PC_EMP", "UNE": "PC_UNE", "INAC": "PC_INAC"}
    s = s[s.apply(lambda r: unite[r.w.split("_")[0]] == r.unit, axis=1)]
    s = s[s.an.between(2015, 2019) | s.an.between(2022, 2025)]
    code = {"EMP": 0, "UNE": 1, "INAC": 2}
    out = {}
    for sx, nom in (("F", "F"), ("M", "H")):
        m = s[s.sex == sx].groupby("w").v.mean() / 100
        Q = np.zeros((3, 3))
        for w, v in m.items():
            a, b = w.split("_")
            Q[code[a], code[b]] = v
        Q = Q / Q.sum(axis=1, keepdims=True)
        Q4 = np.linalg.matrix_power(Q, 4)
        # correction des transitions parasites (erreurs de classement trimestrielles, composées sur quatre trimestres) :
        # mélange avec l'identité pour retrouver une persistance annuelle de l'emploi de 95 % [L : Insee, enquête Emploi,
        # situation sur le marché du travail à un an d'intervalle]
        theta = max(0.0, (PERSISTANCE_EMPLOI - Q4[0, 0]) / (1 - Q4[0, 0]))
        out[nom] = (1 - theta) * Q4 + theta * np.eye(3)
    return out


def groupe_act(age) -> np.ndarray:
    a = np.asarray(age)
    g = np.full(a.shape, -1)
    for i, (a0, a1) in enumerate(GROUPES_ACT):
        g[(a >= a0) & (a <= a1)] = i
    return g


# ------------------------------------------------------------------------------------------------------------------
# Âge d'ouverture des droits et taux d'activité par âge (M9 / M30)
# ------------------------------------------------------------------------------------------------------------------
_CACHE = {}


def aod(generation, regle: str = "actuelle") -> np.ndarray:
    import m9_retraites as R9
    out = np.empty(len(generation))
    for g in np.unique(generation):
        k = (int(g), str(regle))
        if k not in _CACHE:
            _CACHE[k] = R9.aod(int(g), regle)
        out[generation == g] = _CACHE[k]
    return out


def taux_activite_age(sx: str, t: int, regle: str = "actuelle", transmission: float | None = None) -> np.ndarray:
    """Taux d'activité par âge simple 15-74 (M30/M9) sous la règle `regle`, avec la transmission de M31 à l'âge
    effectif (0,6) appliquée à l'écart à la règle actuelle."""
    import m30_population_active as M30
    import m31_marche_travail as M31
    k = ("ta", sx, t, str(regle))
    if k not in _CACHE:
        base = M30.taux_par_age("F" if sx == "F" else "M", t, "actuelle")
        if str(regle) == "actuelle":
            _CACHE[k] = base
        else:
            tr = M31.RETRAITE["transmission"] if transmission is None else transmission
            _CACHE[k] = base + tr * (M30.taux_par_age("F" if sx == "F" else "M", t, regle) - base)
    return _CACHE[k]


# ------------------------------------------------------------------------------------------------------------------
# Une année de transitions et de revenus
# ------------------------------------------------------------------------------------------------------------------
def _aligner(p0: np.ndarray, w: np.ndarray, cible_E: float, cible_U: float, it: int = 60) -> np.ndarray:
    """p0 : n × 3 probabilités (E, U, I). Trouve α_E, α_U tels que Σ w p_E = cible_E, Σ w p_U = cible_U."""
    aE = aU = 0.0
    tot = w.sum()
    cible_E, cible_U = min(max(cible_E, 1e-9), tot * 0.999), min(max(cible_U, 1e-9), tot * 0.999)
    for _ in range(it):
        e = np.exp([aE, aU, 0.0])
        p = p0 * e
        p = p / p.sum(axis=1, keepdims=True)
        sE, sU = (w * p[:, 0]).sum(), (w * p[:, 1]).sum()
        if abs(sE - cible_E) < 1e-6 * tot and abs(sU - cible_U) < 1e-6 * tot:
            break
        # Newton diagonal dans l'espace logit
        jE = (w * p[:, 0] * (1 - p[:, 0])).sum()
        jU = (w * p[:, 1] * (1 - p[:, 1])).sum()
        aE += np.clip((cible_E - sE) / max(jE, 1e-9), -2, 2)
        aU += np.clip((cible_U - sU) / max(jU, 1e-9), -2, 2)
    e = np.exp([aE, aU, 0.0])
    p = p0 * e
    return p / p.sum(axis=1, keepdims=True)


def base_activite(P: pd.DataFrame) -> dict:
    """Structure de l'échantillon de base : taux d'activité et risque relatif de chômage par cellule sexe × groupe."""
    v = P[P.vivant & P.age.between(15, 74)].copy()
    v["g"] = groupe_act(v.age)
    v["act"] = v.etat.isin(["E", "U"]).astype(float)
    v["cho"] = (v.etat == "U").astype(float)
    out = {}
    for (s, g), x in v.groupby(["sexe", "g"]):
        w = x.poids
        a = float(np.average(x.act, weights=w))
        u = float((x.cho * w).sum() / max((x.act * w).sum(), 1e-9))
        out[(s, int(g))] = {"activite": a, "chomage": u}
    u_tot = float((v.cho * v.poids).sum() / (v.act * v.poids).sum())
    for k in out:
        out[k]["risque"] = out[k]["chomage"] / u_tot
    out["u_total"] = u_tot
    # profil de croissance du salaire avec l'âge = pente du profil transversal de l'échantillon de base (log du salaire
    # moyen par âge, lissé) : en régime permanent, les personnes restées en emploi progressent de cette pente plus la
    # croissance générale, et l'effet de composition (entrées de jeunes, sorties de seniors) reste celui de la base
    e = v[(v.etat == "E") & v.age.between(16, 74)]
    m = (e.salaires * e.poids).groupby(e.age).sum() / e.poids.groupby(e.age).sum()
    lg = np.log(m.clip(lower=1.0)).rolling(9, center=True, min_periods=3).mean()
    out["profil_salaire"] = lg.diff().shift(-1).reindex(range(15, 75)).fillna(0.0).clip(-0.02, 0.10)
    return out


def reclasser_base(P: pd.DataFrame, u_cible: float, annee: int = 2024) -> dict:
    """Le recensement compte 3,6 millions de chômeurs déclarés parmi les 15-74 ans, contre 2,3 à 2,4 millions au sens du
    BIT : une partie des chômeurs déclarés appartient au « halo » du chômage (inactifs au sens du BIT). Avant toute
    dynamique, une part tirée au hasard des chômeurs déclarés de chaque cellule est reclassée en inactivité pour que le
    taux de chômage de l'échantillon égale le taux macroéconomique de l'année de base (la structure par âge et sexe du
    chômage est conservée). Les revenus de l'année de base ne changent pas (identité avec la microsimulation
    statique) ; le salaire de référence est conservé pour un retour à l'emploi."""
    v = P.vivant & P.age.between(15, 74)
    E = float(P.poids[v & (P.etat == "E")].sum())
    U = float(P.poids[v & (P.etat == "U")].sum())
    u0 = U / (E + U)
    part = max(0.0, 1 - u_cible * E / ((1 - u_cible) * U))       # U' = u·E/(1 − u)
    idx = P.index[v & (P.etat == "U")]
    sel = idx[uniforme(P.id[idx], annee, "transition") < part]
    P.loc[sel, "etat"] = "I"
    return {"taux_recensement": u0, "taux_cible": u_cible, "part_reclassee": part, "reclasses_pondere": float(P.poids[sel].sum())}


DIFFUSION_SMIC_RHO = 0.5   # résorption annuelle de la diffusion du SMIC au-delà des salariés au SMIC [H] (V7-PA-03)


def annee(etat: dict, t: int, macro: pd.DataFrame, base_act: dict, matrices: dict, regle: str = "actuelle",
          annee_base: int = 2024) -> dict:
    """Statuts et revenus de l'année t (personnes présentes au 1er janvier t, âges au 1er janvier t + 1 déjà
    appliqués par M32 : on utilise l'âge courant). `macro` : trajectoire annuelle du monde (colonnes salaire, pc,
    emploi, chomage, population_active, revenus_patrimoine_menages, ebe_menages, prestations_pensions)."""
    P = etat["P"]
    J = {"annee": t}
    v = P.vivant & P.age.between(15, 74) & (P.etat != "R")
    idx = P.index[v]
    sexe = P.sexe[idx].to_numpy()
    age = P.age[idx].to_numpy()
    prev = P.etat[idx].map({"E": 0, "U": 1, "I": 2}).to_numpy()
    p0 = np.zeros((len(idx), 3))
    for sx in ("F", "H"):
        m = sexe == sx
        p0[m] = matrices[sx][prev[m]]
    # cibles par cellule
    pa_ratio = float(macro.population_active[t] / macro.population_active[annee_base])
    u_t = float(macro.chomage[t]) / 100 + etat.get("ecart_chomage", 0.0)
    g = groupe_act(age)
    w = P.poids[idx].to_numpy()
    cellules = {}
    A_tot = 0.0
    tous = P[P.vivant & P.age.between(15, 74)]
    for sx in ("F", "H"):
        ta_t = taux_activite_age(sx, t, regle)
        ta_0 = taux_activite_age(sx, annee_base, "actuelle")
        for gi, (a0, a1) in enumerate(GROUPES_ACT):
            if (sx, gi) not in base_act:
                continue
            pop_c = float(tous.poids[(tous.sexe == sx) & tous.age.between(a0, a1)].sum())
            evol = float(ta_t[a0 - 15:a1 - 14].mean() / max(ta_0[a0 - 15:a1 - 14].mean(), 1e-6))
            A = pop_c * base_act[(sx, gi)]["activite"] * evol
            cellules[(sx, gi)] = A
            A_tot += A
    # mise à l'échelle sur la population active macroéconomique du monde (évolution depuis l'année de base)
    A0 = etat.setdefault("actifs_base", None)
    if A0 is None:
        etat["actifs_base"] = A0 = A_tot / pa_ratio
    k = (A0 * pa_ratio) / max(A_tot, 1e-9)
    risque_moy = sum(cellules[c] * base_act[c]["risque"] for c in cellules) / max(sum(cellules.values()), 1e-9)
    nouv = np.empty(len(idx), dtype=object)
    uu = uniforme(P.id[idx], t, "transition")
    retraites = np.zeros(len(idx), dtype=bool)
    a_ouv = aod(P.generation[idx].to_numpy(), regle) - 2.0          # départs anticipés (carrières longues) [H]
    if "trim" in P.columns and etat.get("tau") is not None:
        # V3-02 : après 55 ans, la sortie d'activité dépend du droit au taux plein (choix du moment du départ)
        import m35_carrieres as M35
        sen = np.where(age >= 55)[0]
        if len(sen):
            peut, _, dreq_s = M35.droit_de_liquider(P, idx[sen], regle, t)
            plein = peut & (P.trim[idx[sen]].to_numpy() >= dreq_s)
            f = np.where(plein, M35.FACTEUR_SORTIE, np.where(peut, 1.0, 1 / M35.FACTEUR_SORTIE))
            p0[sen, 2] = p0[sen, 2] * f
            p0[sen] = p0[sen] / p0[sen].sum(axis=1, keepdims=True)
    for (sx, gi), A in cellules.items():
        m = (sexe == sx) & (g == gi)
        if not m.any():
            continue
        A_c = A * k
        U_c = A_c * u_t * base_act[(sx, gi)]["risque"] / max(risque_moy, 1e-9)
        # les retraités ne sont pas dans `idx` : la cible d'actifs porte sur la cellule entière, retraités compris
        p = _aligner(p0[m], w[m], A_c - U_c, U_c)
        cp = np.cumsum(p, axis=1)
        ui = uu[m]
        etat_c = np.where(ui < cp[:, 0], "E", np.where(ui < cp[:, 1], "U", "I"))
        nouv[m] = etat_c
        cellules[(sx, gi)] = {"actifs_cible": A_c, "chomeurs_cible": U_c,
                              "actifs": float(w[m][etat_c != "I"].sum()), "chomeurs": float(w[m][etat_c == "U"].sum())}
    nouv[nouv == None] = "I"  # noqa: E711
    # liquidation : sortie d'activité (ou inactivité) au-delà de l'âge d'ouverture anticipée
    carrieres = "trim" in P.columns and etat.get("tau") is not None
    if carrieres:
        # V3-02 (M35) : liquidation selon l'AOD, la durée requise et les carrières longues de la génération
        import m35_carrieres as M35
        cand = np.where((nouv == "I") & (age >= 55))[0]
        retraites = np.zeros(len(idx), dtype=bool)
        if len(cand):
            peut, aod_c, dreq_c = M35.droit_de_liquider(P, idx[cand], regle, t)
            u_r = uniforme(P.id[idx[cand]], t, "retraite")
            plein = P.trim[idx[cand]].to_numpy() >= dreq_c
            ancien_c = P.etat[idx[cand]].to_numpy()
            # sortie d'activité de l'année : liquidation si possible ; inactif déjà présent : liquidation s'il a la durée
            # requise, sinon une chance sur deux par an, d'office à l'âge d'annulation de la décote
            retraites[cand] = peut
            # sans le taux plein, une personne inactive ou au chômage de longue durée liquide au taux plein au titre de
            # l'inaptitude ou de l'ex-invalidité avec la probabilité P_INAPTE (sans décote)
            inapte = (ancien_c == "I") & ~plein & (u_r < M35.P_INAPTE)
            P.loc[idx[cand][peut & inapte], "inapte"] = True
    else:
        retraites = (nouv == "I") & (age >= a_ouv) & (age >= 55)
    nouv = np.where(retraites, "R", nouv)
    ancien = P.etat[idx].to_numpy()
    # ------------------------------------------------------------------------------------------- revenus d'activité
    sal = P.salaires[idx].to_numpy().copy()
    sal_ref = P.sal_ref[idx].to_numpy().copy()
    dc = P.duree_chomage[idx].to_numpy().copy()
    us = uniforme(P.id[idx], t, "salaire")
    from scipy.stats import norm
    eps = norm.ppf(np.clip(us, 1e-6, 1 - 1e-6)) * SIGMA_SALAIRE - SIGMA_SALAIRE ** 2 / 2
    reste_E = (ancien == "E") & (nouv == "E")
    prof = base_act["profil_salaire"].reindex(age[reste_E] - 1).fillna(0.0).to_numpy() if "profil_salaire" in base_act \
        else profil_age_salaire(age[reste_E])
    sal[reste_E] = sal_ref[reste_E] * np.exp(prof + eps[reste_E])
    entre_E = (ancien != "E") & (nouv == "E")
    # salaire moyen par cellule (sexe × groupe) des personnes restées en emploi
    df = pd.DataFrame({"s": sexe, "g": g, "sal": sal, "w": w, "m": reste_E})
    moy_c = df[df.m].assign(x=lambda d: d.sal * d.w).groupby(["s", "g"]).x.sum() / df[df.m].groupby(["s", "g"]).w.sum()
    moy_glob = float((df.sal * df.w)[df.m].sum() / df.w[df.m].sum()) if df.m.any() else 25_000.0
    cell_moy = pd.Series(list(zip(sexe, g))).map(moy_c).fillna(moy_glob).to_numpy()
    sal[entre_E] = SALAIRE_EMBAUCHE * cell_moy[entre_E] * np.exp(eps[entre_E])
    emp = nouv == "E"
    # V7-PA-03 (audit V7) : hausse du SMIC diffusée selon le rang de salaire (M31 : groupes par part de l'emploi,
    # diffusion centrale 100/50/25/10/0 %) ; la part au-delà des salariés au SMIC se résorbe (ρ = 0,5 par an [H]) ;
    # la masse reste alignée sur la macro (la répartition change, pas le total)
    sm = etat.get("smic_mesure")
    if sm and t >= sm[1] and emp.sum() > 100:
        import m31_marche_travail as M31
        h, d0 = sm
        parts = np.cumsum([g[0] for g in M31.SMIC_GROUPES.values()])
        dif = np.array(M31.SMIC_DIFFUSION["centrale"])
        perm = np.array([1.0] + [0.0] * (len(dif) - 1))
        f = lambda k: 1 + h * (perm + (dif - perm) * DIFFUSION_SMIC_RHO ** k)
        rel = f(t - d0) / (f(t - d0 - 1) if t > d0 else 1.0)
        rang = pd.Series(sal[emp]).rank(pct=True).to_numpy()
        grp = np.searchsorted(parts / parts[-1], rang, side="left").clip(0, len(dif) - 1)
        sal[emp] = sal[emp] * rel[grp]
    # alignement de la masse : salaire moyen par personne en emploi = évolution du salaire par tête macroéconomique
    w_sal_base = etat.setdefault("salaire_moyen_base", None)
    if w_sal_base is None:
        b = P[P.vivant & (P.etat == "E")]
        etat["salaire_moyen_base"] = w_sal_base = float((b.salaires * b.poids).sum() / b.poids.sum())
    # V7-PA-01 : l'indice d'alignement est celui de la masse salariale TOTALE par salarié (marchand et public, point
    # d'indice compris) quand M34 le fournit ; sinon, salaire marchand par tête (comportement antérieur)
    col = "salaire_alignement" if "salaire_alignement" in macro else "salaire"
    cible_moy = w_sal_base * float(macro[col][t] / macro[col][annee_base])
    moy = float((sal[emp] * w[emp]).sum() / max(w[emp].sum(), 1e-9))
    ks = cible_moy / max(moy, 1e-9)
    sal[emp] *= ks
    J["facteur_alignement_salaires"] = ks
    sal_ref = np.where(emp, sal, sal_ref * float(macro.salaire[t] / macro.salaire[t - 1]))
    # chômeurs : allocation (comptée avec les salaires imposables), durée d'épisode
    cho = nouv == "U"
    dc = np.where(cho, dc + 1, 0)
    sal[cho] = sal_ref[cho] * np.where(dc[cho] <= 1, REMPLACEMENT_CHOMAGE[1], REMPLACEMENT_CHOMAGE[2])
    ina = nouv == "I"
    sal[ina] = 0.0
    # ------------------------------------------------------------------------------------------- liquidations
    pens = P.pensions[idx].to_numpy().copy()
    liq = nouv == "R"
    pc_ratio = float(macro.pc[t] / macro.pc[annee_base])
    if carrieres and liq.any():
        pens[liq] = M35.liquider(P, idx[liq], regle, t, etat["tau"], pc_ratio) + pens[liq]
    else:
        pens[liq] = np.where(sal_ref[liq] > 0, TAUX_REMPLACEMENT * sal_ref[liq], 0.7 * ASPA_2024 * pc_ratio) + pens[liq]
    sal[liq] = 0.0
    # heures supplémentaires et salaires de source étrangère : suivent le salaire des personnes restées en emploi
    ratio = np.where(reste_E & (P.salaires[idx].to_numpy() > 0), sal / np.maximum(P.salaires[idx].to_numpy(), 1e-9), 0.0)
    for c in ("hs", "sal_etranger"):
        P.loc[idx, c] = P[c][idx].to_numpy() * ratio
    P.loc[idx, "etat"] = nouv
    P.loc[idx, "salaires"] = sal
    P.loc[idx, "sal_ref"] = sal_ref
    P.loc[idx, "duree_chomage"] = dc
    P.loc[idx, "pensions"] = pens
    P.loc[idx[liq], "annee_liquidation"] = t
    P.loc[idx, "TACT"] = pd.Series(nouv).map({"E": "11", "U": "12", "R": "21", "I": None}).to_numpy()
    P.loc[idx[nouv == "I"], "TACT"] = np.where(age[nouv == "I"] < 26, "22", "24")
    # personnes hors 15-74 ans : les 75 ans et plus encore actifs partent à la retraite ; les moins de 15 ans restent I
    vieux = P.vivant & (P.age >= 75) & P.etat.isin(["E", "U", "I"])
    if carrieres and vieux.any():
        P.loc[vieux, "pensions"] += M35.liquider(P, P.index[vieux], regle, t, etat["tau"], pc_ratio) * (P.trim[vieux] > 0)
        P.loc[vieux, "annee_liquidation"] = t
    else:
        P.loc[vieux & (P.etat != "I"), "pensions"] += TAUX_REMPLACEMENT * P.loc[vieux & (P.etat != "I"), "sal_ref"]
    P.loc[vieux, "etat"] = "R"
    P.loc[vieux, "salaires"] = 0.0
    P.loc[vieux, "TACT"] = "21"
    if carrieres:
        M35.prolonger(P, t, float(macro.pc[t] / macro.pc[t - 1]))
        nl = P.vivant & (P.annee_liquidation == t) & (P.age < 75)
        J["liquidants"] = {"age_moyen_H": float(np.average(P.age[nl & (P.sexe == "H")], weights=P.poids[nl & (P.sexe == "H")])) if (nl & (P.sexe == "H")).any() else None,
                           "age_moyen_F": float(np.average(P.age[nl & (P.sexe == "F")], weights=P.poids[nl & (P.sexe == "F")])) if (nl & (P.sexe == "F")).any() else None,
                           "part_decote": float(np.average(P.decote_trim[nl] > 0, weights=P.poids[nl])) if nl.any() else None,
                           "part_surcote": float(np.average(P.surcote_trim[nl] > 0, weights=P.poids[nl])) if nl.any() else None,
                           "pension_F_sur_H": float(np.average(P.pensions[nl & (P.sexe == "F")], weights=P.poids[nl & (P.sexe == "F")]) /
                                                    np.average(P.pensions[nl & (P.sexe == "H")], weights=P.poids[nl & (P.sexe == "H")]))
                           if (nl & (P.sexe == "F")).any() and (nl & (P.sexe == "H")).any() else None,
                           "trim_moyen": float(np.average(P.trim[nl], weights=P.poids[nl])) if nl.any() else None,
                           "nombre_pondere": float(P.poids[nl].sum())}
    # ------------------------------------------------------------------------------------------- pensions en cours
    # revalorisation sur les prix (pensions déjà en cours au 1er janvier), puis alignement de la masse sur la macro
    deja = P.vivant & (P.etat == "R") & (P.annee_liquidation < t)
    P.loc[deja, "pensions"] *= float(macro.pc[t - 1] / macro.pc[t - 2]) if (t - 2) in macro.index else 1.0
    if "prestations_pensions" in macro.columns:
        pm_base = etat.setdefault("masse_pensions_base", None)
        if pm_base is None:
            b = P[P.vivant]
            etat["masse_pensions_base"] = pm_base = float((b.pensions * b.poids).sum())
        cible = pm_base * float(macro.prestations_pensions[t] / macro.prestations_pensions[annee_base])
        masse = float((P.pensions * P.poids)[P.vivant].sum())
        kp = cible / max(masse, 1e-9)
        P.loc[P.vivant, "pensions"] *= kp
        J["facteur_alignement_pensions"] = kp
    # ------------------------------------------------------------------------------------------- autres revenus
    F = etat["F"]
    if "revenus_patrimoine_menages" in macro.columns:
        cap = macro.revenus_patrimoine_menages + macro.ebe_menages
        F["reste"] = F["reste_base"] * float(cap[t] / cap[annee_base]) if "reste_base" in F else F["reste"]
    J["cellules"] = {f"{s}{g_}": v_ for (s, g_), v_ in cellules.items()}
    J["emploi_pondere"] = float(P.poids[P.vivant & (P.etat == "E")].sum())
    J["chomage_pondere"] = float(P.poids[P.vivant & (P.etat == "U")].sum())
    J["retraites_pondere"] = float(P.poids[P.vivant & (P.etat == "R")].sum())
    J["liquidations_pondere"] = float(w[liq].sum())
    J["taux_chomage_micro"] = J["chomage_pondere"] / max(J["emploi_pondere"] + J["chomage_pondere"], 1e-9)
    etat.setdefault("journal_m33", []).append(J)
    return etat
