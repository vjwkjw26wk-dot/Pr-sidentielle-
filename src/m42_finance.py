"""Consolidation C, chantier C4 (11 déc. 2026) — mécanisme « finance_v1 » : patrimoine des ménages, effets de richesse,
taux réel en niveau dans la consommation, coût d'usage du capital en taux réel, transmission des taux de marché aux taux
privés ré-estimée. Rapport : labo/fiches/C4/RAPPORT.md ; estimations : labo/fiches/C4/c4_estimation.py.

Un mécanisme corrige ou remplace des équations du cœur M8 par des crochets (m8_modele._crochet) :
    f(valeur_par_defaut, ctx) -> nouvelle valeur
ctx = variables locales de M8 au point d'appel (lecture seule, sauf les dictionnaires d'état A, H, niv, etat et ctx["self"]).
Activation : M8.SPEC["mecanismes"] = ("finance_v1", ...) (configuration pC4 de m23_regimes).

Principe (mode « ecart », défaut) : les canaux agissent EN ÉCART À LA TRAJECTOIRE DE RÉFÉRENCE DU MÊME RÉGIME. La
simulation de référence (sans `Exogenes.u_reference`) enregistre ses états (patrimoine, taux, coût d'usage) dans
REFERENCES, indexés par (année, chômage de la référence) ; une variante (m23.evaluer : `u_reference` posé) les retrouve
par `ex.u_reference[t]`. La référence calibrée est donc inchangée par construction (la calibration de pC1 est
réutilisée : « mecanismes » n'entre pas dans la clé du cache de m8_reference). Le mode « niveau » (diagnostic) applique
les mêmes équations en écart à 2026 : il modifie la référence, dont la fermeture Z absorbe l'écart (voir le rapport).

Équations (t ≥ DEBUT ; W en M€ courants ; pc prix de la consommation ; C volume) :
  Patrimoine financier net  Wf_t = Wf_{t−1} + Eq_{t−1}·(g_t·V_t/V_{t−1} − 1) + CF_t,   CF = RDB − pc·C − I_logement
                            Eq_t = Eq_{t−1}·g_t·V_t/V_{t−1} + s_eq·CF_t   (actions et parts de fonds, valorisées)
                            g_t = PIB nominal_t / PIB nominal_{t−1} [H] ; V_t = exp(−η_eq·r^OAT_réel,t)
  Patrimoine immobilier     Wi_t = Wi_{t−1}·(1 − δ_i)·Ph_t/Ph_{t−1} + I_logement,t ; Ph_t = RDB_t·exp(y_t) ;
                            y_t = y_{t−1} + γ_i·(−η_i·r^créd_réel,t − y_{t−1})   (prix immobiliers / revenu)
  Consommation (MCE)        cible : ln C = ln RDBr + s ; s_t = Σ_k PMC_k·(W_k/pc − W_k^ref/pc^ref)_t / C^ref_t
                            − ψ_L/100·(r^créd_réel − r^ref)_t ;  ΔlnC += −λ_C·s_{t−1}  (λ_C : rappel estimé de M7)
                            + correction du terme de court terme existant (PSI_TAUX × Δ taux réel) pour le taux privé
                            ré-estimé (pas de double compte : PSI_TAUX = impact, ψ_L = long terme, voir rapport)
  Coût d'usage              L_t = ln[(max(r^SNF_t − π^FBCF_t, −5)/100 + δ)·(p_I/p_PIB)_{t−1}/(1 − τ)] (taux RÉEL et prix
                            relatif, comme l'estimation de M7) ; lcu = lcu^ref + L − L^ref
  Transmission              r^k_t = r^k,ref_t + Σ_j R^k_i[j]·Δ(Δi)_{t−j} + R^k_oat[j]·Δ(Δoat)_{t−j}, R = réponses
                            annuelles moyennes à un échelon permanent, MCE mensuelle MIR 2003-2025 (c4_estimation.py)
"""
import numpy as np

import m8_modele as M8

DEBUT = 2027

# ------------------------------------------------------------------------------------------------------- paramètres
# Valeurs centrales ; fourchettes et sources : labo/fiches/C4/RAPPORT.md §2. Étiquettes : [D] donnée, [E] estimé,
# [L] littérature, [H] hypothèse, [A] approximation.
PARAMS = {
    "mode": "ecart",          # "ecart" (défaut : référence inchangée) | "niveau" (diagnostic, écart à 2026)
    # patrimoine initial (fin 2025, comptes de patrimoine, Eurostat nasa_10_f_bs / nama_10_nfa_bs, S14_S15) en
    # multiple du RDB 2025 (1 949,5 Md€), appliqué au RDB simulé de 2026 [D]
    "wf_rdb": 5344.19 / 1949.517,     # patrimoine financier net 5 344 Md€ (actifs 7 455, passifs 2 111) [D]
    "eq_rdb": 2403.17 / 1949.517,     # actions et parts de fonds (F5) 2 403 Md€ [D]
    "wi_rdb": 9645.89 / 1949.517,     # logements (N111N) + terrains bâtis (N211N) 9 646 Md€ [D]
    "s_eq": 2403.17 / 7455.40,        # part de l'épargne financière placée en actions et fonds (part de F5 dans les
                                      # actifs financiers, 32 %) [A]
    "delta_i": 0.02 * 0.47,           # dépréciation du patrimoine immobilier : 2 %/an sur les logements (≈ 47 % du
                                      # patrimoine immobilier en 2025, le reste en terrains non dépréciés) [A]
    # propensions marginales de long terme à consommer le patrimoine (euros de consommation par euro de patrimoine réel)
    "pmc_fin": 0.02,          # [E/L] estimé 0,027 (t = 2,7 ; 1996-2019, 24 obs., avec patrimoine immobilier) ; littérature
                              # française 0,01-0,03 (Chauvin-Damette 2011 ; Arrondel-Lamarche-Savignac 2015, BdF DT 552)
    "pmc_immo": 0.0,          # [E/L] estimé −0,007 (t = −2,8) : pas d'effet de richesse immobilière agrégé en France ;
                              # littérature : faible ou nul (mêmes sources) ; sensibilité 0,01
    "psi_niveau": 0.2,        # [L] semi-élasticité de LONG TERME de la consommation au taux réel des crédits aux ménages
                              # (% par point) ; = PSI_TAUX (impact) : l'effet d'impact devient permanent ; fourchette 0,1-0,4
                              # (Mésange, FR-BDF, cf. m23.STRUCTURELS) ; estimation 1980-2019 : signe opposé, non retenue
    # valorisation des actifs
    "eta_eq": 0.05,           # [L/H] baisse des cours des actions (log) par point de taux réel long (OAT) ; Bernanke-Kuttner
                              # (2005) : ≈ −4 % pour +1 pt de surprise monétaire ; fourchette 0-0,15
    "eta_immo": 0.10,         # [E] semi-élasticité de long terme du rapport prix immobiliers / revenu au taux réel :
                              # 0,096 (1996-2019, t = −1,4) ; 0,157 (1980-2019, t = −2,2)
    "gamma_immo": 0.11,       # [E] vitesse d'ajustement annuelle du rapport patrimoine immobilier / RDB (1996-2019)
    # coût d'usage : part des obligations dans l'endettement externe des SNF (titres de dette F3 718 Md€, Eurostat ;
    # crédits des IFM 1 474 Md€, BCE BSI, 2026) [D] : les obligations suivent l'OAT, immédiatement [H]
    "part_obligataire_snf": 718.0 / (718.0 + 1474.5),
    "transmission": True,     # remplace la transmission de M24 par celle ré-estimée (ci-dessous)
    # réponses annuelles moyennes (années 1 à 5) des taux des crédits nouveaux à un échelon permanent de +1 pt de
    # l'Euribor 3 mois (i) ou de l'OAT 10 ans, MCE mensuelle 2003-01/2025-12 (MIR, BCE) [E] (c4_estimation.json)
    "R_snf_i": (0.706, 0.710, 0.710, 0.710, 0.710),
    "R_snf_oat": (0.066, 0.085, 0.086, 0.086, 0.086),
    "R_men_i": (0.198, 0.277, 0.311, 0.326, 0.333),
    "R_men_oat": (0.146, 0.353, 0.444, 0.484, 0.501),
    # logement (crochet « dIm » proposé, inactif tant que M8 ne l'appelle pas) : semi-élasticité de l'investissement en
    # logement au taux réel des crédits à l'habitat (% par point), ajustement en niveau à la vitesse γ_I [L, NV]
    "eps_logement": 3.0, "gamma_logement": 0.5,
    # chocs de diagnostic : {année: log} sur le prix des logements (relatif au revenu)
    "choc_prix_immo": {},
}

# états des simulations de référence : {(année, chômage de la référence): {...}}
REFERENCES = {}
_AVERTIS = set()
DERNIER_ETAT = None


def _st(A):
    return A.setdefault("_c4", {})


def _mode():
    return PARAMS["mode"]


def _ref(ctx, t):
    """État de la référence du même régime à l'année t (variante) ; None en simulation de référence ou en mode niveau."""
    ex = ctx["ex"]
    if _mode() != "ecart" or getattr(ex, "u_reference", None) is None:
        return None
    u = ex.u_reference.get(t)
    r = REFERENCES.get((t, float(u))) if u is not None else None
    if r is None and t not in _AVERTIS:
        _AVERTIS.add(t)
        print(f"[m42_finance] référence introuvable pour {t} : canaux C4 neutres dans cette variante "
              "(simuler d'abord la référence du même régime dans ce processus)")
    return r


def _ecart_taux(ex, rf, t):
    """Écarts (variante − référence) de l'Euribor et de l'OAT de l'année t."""
    if rf is None:
        return 0.0, 0.0
    tc = getattr(ex, "taux_court", None)
    di = (float(tc[t]) - rf["i"]) if (tc is not None and t in tc.index and rf["i"] is not None) else 0.0
    do = float(ex.taux_long.get(t, ex.taux_long.iloc[-1])) - rf["oat"]
    return di, do


def _transmis(st, t, di, do, Ri, Ro):
    """Σ_j R[j]·(variation de l'écart l'année t − j) : réponse à une suite d'échelons."""
    def ecarts(a):
        if a < DEBUT:
            return 0.0, 0.0
        return (di, do) if a == t else (st[a]["di"], st[a]["do"])
    out = 0.0
    for j in range(0, t - DEBUT + 1):
        a = t - j
        (i1, o1), (i0, o0) = ecarts(a), ecarts(a - 1)
        k = min(j, len(Ri) - 1)
        out += Ri[k] * (i1 - i0) + Ro[k] * (o1 - o0)
    return out


def _taux_corriges(ctx, t):
    """Taux privés de l'année t après transmission ré-estimée : (ménages, SNF composite, écarts i et OAT)."""
    ex, A = ctx["ex"], ctx["A"]
    rm = M8._taux_prive(ex, "taux_prive_menages", t)
    re = M8._taux_prive(ex, "taux_prive_entreprises", t)
    rf = _ref(ctx, t)
    di, do = _ecart_taux(ex, rf, t)
    if rf is None or not PARAMS["transmission"]:
        # sans référence : taux de M24 ; la part obligataire de la dette des SNF suit l'OAT
        po = PARAMS["part_obligataire_snf"]
        oat = float(ex.taux_long.get(t, ex.taux_long.iloc[-1]))
        return rm, (1 - po) * re + po * oat, di, do
    st = _st(A)
    p, po = PARAMS, PARAMS["part_obligataire_snf"]
    em = _transmis(st, t, di, do, p["R_men_i"], p["R_men_oat"])
    eb = _transmis(st, t, di, do, p["R_snf_i"], p["R_snf_oat"])
    rm_ = rf["rm"] + em
    re_ = (1 - po) * (rf["re_bancaire"] + eb) + po * (rf["oat"] + do)
    return rm_, re_, di, do


def _cout_usage_reel(ctx, t, re_):
    A = ctx["A"]
    pi_I = 100 * np.log(ctx["pi_idx"] / A["pi_idx"][t - 1]) if (t - 1) in A.get("pi_idx", {}) else 0.0
    rel = A["pi_idx"][t - 1] / A["ppib"][t - 1] if (t - 1) in A.get("pi_idx", {}) and (t - 1) in A["ppib"] else 1.0
    return float(np.log((max(re_ - pi_I, -5) / 100 + M8.E.DELTA_USAGE) * rel / (1 - ctx["tau"] / 100)))


def _taux_reel_men(ctx, t, rm_):
    A = ctx["A"]
    return rm_ - 100 * np.log(A["pc"][t - 1] / A["pc"][t - 2]) if (t - 2) in A["pc"] else rm_


# ------------------------------------------------------------------------------------------------------------ crochets
def _lcu(lcu, ctx):
    t = ctx["t"]
    if t < DEBUT:
        return lcu
    rm_, re_, di, do = _taux_corriges(ctx, t)
    L = _cout_usage_reel(ctx, t, re_)
    if _mode() == "niveau":
        L0 = _st(ctx["A"]).get("L_base")
        return lcu if L0 is None else (L - L0)
    rf = _ref(ctx, t)
    if rf is None:
        return lcu
    return rf["lcu"] + L - rf["L"]


def _cible_conso(A, t, rf):
    """Déplacement s_t de la cible de long terme de la consommation (log), états de fin d'année t."""
    p, s = PARAMS, A["_c4"].get(t)
    if s is None or "wf" not in s:
        return 0.0
    if _mode() == "niveau":
        b = A["_c4"].get(DEBUT - 1)
        if b is None:
            return 0.0
        ref = {"wf": b["wf"] * s["pc"] / b["pc"] * s["cvol"] / b["cvol"], "wi": b["wi"] * s["pc"] / b["pc"] * s["cvol"] / b["cvol"],
               "pc": s["pc"], "cvol": s["cvol"], "rr": b["rr"]}
    elif rf is None:
        return 0.0
    else:
        ref = rf
    w = (p["pmc_fin"] * (s["wf"] / s["pc"] - ref["wf"] / ref["pc"]) + p["pmc_immo"] * (s["wi"] / s["pc"] - ref["wi"] / ref["pc"])) / ref["cvol"]
    return w - p["psi_niveau"] / 100 * (s["rr"] - ref["rr"])


def _dC(dC, ctx):
    t, A = ctx["t"], ctx["A"]
    if t < DEBUT:
        return dC
    lam = float(ctx["rc"]["ecart_1"])
    rf1 = _ref(ctx, t - 1) if t - 1 >= DEBUT else None
    s1 = _cible_conso(A, t - 1, rf1) if t - 1 >= DEBUT else 0.0
    # court terme : le terme existant −PSI_TAUX·Δ(taux réel) reçoit le taux privé ré-estimé
    rm_, re_, di, do = _taux_corriges(ctx, t)
    corr_t = rm_ - M8._taux_prive(ctx["ex"], "taux_prive_menages", t)
    corr_1 = A["_c4"].get(t - 1, {}).get("corr_m", 0.0)
    psi = M8._par(ctx["ex"], "PSI_TAUX")
    return dC - lam * s1 - psi / 100 * (corr_t - corr_1)


def _dIm(dIm, ctx):
    """Crochet PROPOSÉ (labo/propositions/C4_crochets.md) : investissement en logement des ménages, effet du taux réel des
    crédits à l'habitat en niveau (écart à la référence), ajusté à la vitesse γ_I. Inactif tant que M8 ne l'appelle pas."""
    t, A = ctx["t"], ctx["A"]
    if t < DEBUT:
        return dIm
    s = A["_c4"]
    x1 = s.get(t - 1, {}).get("x_log", 0.0)
    rf1 = _ref(ctx, t - 1)
    ecart = (s[t - 1]["rr"] - rf1["rr"]) if (rf1 is not None and (t - 1) in s and "rr" in s[t - 1]) else 0.0
    cible = -PARAMS["eps_logement"] / 100 * ecart
    x = x1 + PARAMS["gamma_logement"] * (cible - x1)
    A["_c4"].setdefault(t, {})["x_log_courant"] = x
    return dIm + (x - x1)


def _fin_annee(_, ctx):
    t, A, ex = ctx["t"], ctx["A"], ctx["ex"]
    st = _st(A)
    if t <= ctx["self"].B + 1:
        st.clear()
    p = PARAMS
    pc, C = float(ctx["pc"]), float(ctx["C_cn"])
    rdb = float(ctx["rdb"])
    m, B = ctx["m"], ctx["self"].B
    pib_nom = float(A["pib_nom_idx"][t])
    global DERNIER_ETAT
    DERNIER_ETAT = st                                   # diagnostic : états de la dernière simulation
    if t < DEBUT - 1:
        return None
    rm_, re_, di, do = _taux_corriges(ctx, t)
    rr = _taux_reel_men(ctx, t, rm_)
    oat = float(ex.taux_long.get(t, ex.taux_long.iloc[-1]))
    r_oat = oat - (100 * np.log(A["pc"][t - 1] / A["pc"][t - 2]) if (t - 2) in A["pc"] else 0.0)
    L = _cout_usage_reel(ctx, t, re_)
    rec = st.setdefault(t, {})
    # cvol : consommation en volume (unités des comptes de M8) ; corr_m : correction du taux des ménages (transmission)
    rec.update(rm=rm_, re=re_, pc=pc, cvol=C, rr=rr, r_oat=r_oat, L=L, pib_nom=pib_nom, rdb=rdb, di=di, do=do,
               corr_m=rm_ - M8._taux_prive(ex, "taux_prive_menages", t))
    if t == DEBUT - 1:
        st["L_base"], st["rr_base"] = L, rr
    if t >= DEBUT - 1:
        # D8 (13 déc. 2026) : part de la fermeture en consommation alignée sur m8 (0,6 codé en dur auparavant) ;
        # prélèvements sur le patrimoine des ménages (routage des mesures) déduits de leur flux financier
        c_z = (1 - M8.SPEC.get("fermeture_part_investissement", 0.4)) * ctx["z_dev"] * m.c[B] / ctx["dem0"]["C"]
        c_nom = (C + c_z) * pc
        i_log = float(ctx["dl"].i_cp[B]) * ctx["Imen"] / A["Imen"][B] * ctx["pi_idx"]
        cf = rdb - c_nom - i_log - M8.routage_prelevements(ctx["ex"], t, pib_nom * float(m.pib_cp[B]))
        if t == DEBUT - 1 or (t - 1) not in st or "wf" not in st[t - 1]:
            rec.update(wf=p["wf_rdb"] * rdb, eq=p["eq_rdb"] * rdb, wi=p["wi_rdb"] * rdb, y=0.0, V=np.exp(-p["eta_eq"] * r_oat))
        else:
            s1 = st[t - 1]
            g = pib_nom / s1["pib_nom"]
            V = np.exp(-p["eta_eq"] * r_oat)
            gain = s1["eq"] * (g * V / s1["V"] - 1)
            # rapport prix / revenu : cible −η_i·(r_réel − r_réel 2026), ajustement partiel γ_i ; choc de diagnostic
            y = (s1["y"] + p["gamma_immo"] * (-p["eta_immo"] * (rr - st["rr_base"]) - s1["y"])
                 + float((getattr(ex, "c4_choc_prix_immo", None) or p["choc_prix_immo"]).get(t, 0.0)))
            ph = (rdb / s1["rdb"]) * np.exp(y - s1["y"])
            rec.update(wf=s1["wf"] + gain + cf, eq=s1["eq"] * g * V / s1["V"] + p["s_eq"] * cf,
                       wi=s1["wi"] * (1 - p["delta_i"]) * ph + i_log, y=y, V=V)
        rec.update(cf=cf, i_log=i_log, c_nom=c_nom)
        if "x_log_courant" in rec:
            rec["x_log"] = rec.pop("x_log_courant")
    # simulation de référence (pas de u_reference) : enregistrement des états pour les variantes
    if getattr(ex, "u_reference", None) is None and t >= DEBUT - 1:
        tc = getattr(ex, "taux_court", None)
        po = p["part_obligataire_snf"]
        REFERENCES[(t, float(ctx["u_cur"]))] = {
            "i": float(tc[t]) if (tc is not None and t in tc.index) else None, "oat": oat,
            "rm": M8._taux_prive(ex, "taux_prive_menages", t), "re_bancaire": M8._taux_prive(ex, "taux_prive_entreprises", t),
            "lcu": float(ctx["lcu"]), "L": L, "rr": rr, "pc": pc, "cvol": C,
            "wf": rec.get("wf"), "wi": rec.get("wi"), "re": (1 - po) * M8._taux_prive(ex, "taux_prive_entreprises", t) + po * oat}
    return None


CROCHETS = {"lcu": _lcu, "dC": _dC, "fin_annee": _fin_annee, "dIm": _dIm}

M8.MECANISMES["finance_v1"] = CROCHETS
