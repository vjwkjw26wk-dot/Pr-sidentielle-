"""Chantier Z1 (10 déc. 2026, L2-03) — outils communs : chocs simples, programmes (traductions v4.0), indicateurs en
écart à la référence du même monde, décomposition du chômage structurel endogène u* et de l'écart d'emploi qui alimente
la fermeture des variantes Zdev.

Rappel (src/m8_modele.py, fermeture en écart à la référence) :
    Zdev_t = Zdev_{t-1} + ρ · OKUN/100 · g_{t-1},   g = (u − u*) − (u − u*)_réf   [ρ = 0,10, OKUN = 1,5]
    u − u* = 100 (N* − N) / PA,   N* = PA (1 − u*/100),   u* = u_base + (σ_W · coin + smic_ws) / (β · ASYM)
Zdev est servi à la production (60 % consommation, 40 % investissement) sans contrepartie dans les comptes (p10, p13).
"""
import copy
import pathlib
import sys

R = pathlib.Path(__file__).resolve().parents[3]
for p in ("src", "", "tests", "labo/banc", "labo/fiches/V3", "labo/fiches/V8", "labo/fiches/V4", "labo/fiches/L1"):
    if str(R / p) not in sys.path:
        sys.path.insert(0, str(R / p))
import numpy as np
import pandas as pd
import m23_regimes as G
import m8_modele as M8
import m30_population_active as M30

OUT = pathlib.Path(__file__).parent / "resultats"
OUT.mkdir(exist_ok=True)
ANNEES = list(range(2027, 2047))
HOR = (2031, 2036, 2046)
CAND = ("melenchon", "le_pen", "philippe")


def choc_productivite(mod, ex):
    """+1 % de productivité par tête, en niveau, à partir de 2027 (même définition que labo/fiches/A/a6)."""
    ex.productivite = pd.Series({t: (0.01 if t == 2027 else 0.0) for t in range(2023, 2048)})


def choc_population_active(mod, ex):
    """−1 % de population active (composante « autres » de M30) à partir de 2027 (définition de MAC/calibrage_rho,
    avancée d'un an)."""
    M30.poser(ex, "autres", {t: (-0.01 * float(ex.population_active[t]) if t >= 2027 else 0.0) for t in ex.population_active.index})


def choc_depense(mod, ex):
    """+1 pt de PIB de consommation publique en volume (hors rémunérations et avec elles, au prorata) à partir de 2027 :
    l'indice de volume est relevé de 1 % du PIB de base / part de la consommation publique dans le PIB de base."""
    m, B = mod.macro, mod.B
    part = float(m.g_cp[B] / m.pib_cp[B])
    g = ex.conso_publique.copy().astype(float)
    for t in g.index:
        if t >= 2027:
            g[t] = g[t] * (1 + 0.01 / part)
    ex.conso_publique = g


def programmes():
    """Programmes v4.0 (traductions v802 reprises du cache) + chocs simples."""
    import m25_programmes as P
    from v802_sensibilites import traductions
    env5, env5h = G.Environnement.charger("p5", "part_constante"), G.Environnement.charger("p5", "historique")
    trads = traductions(env5, env5h)
    progs = {c: P.programme(trads[c][0]) for c in CAND}
    progs["productivite_+1%"] = G.Programme("prod", choc_productivite, "prod")
    progs["pop_active_-1%"] = G.Programme("pa", choc_population_active, "pa")
    progs["depense_+1pt"] = G.Programme("g", choc_depense, "g")
    return progs


def exogenes_programme(env, prog, variante_env=None):
    """Exogènes de la variante après application du programme (sans la règle budgétaire, qui n'agit pas sur u* ni PA)."""
    ex = copy.deepcopy(env.R["exogenes"])
    if variante_env is not None:
        variante_env(env.mod, ex)
    if prog is not None and prog.appliquer is not None:
        prog.appliquer(env.mod, ex)
    return ex


def ustar_composantes(env, ex, t):
    """Chômage structurel endogène et ses composantes (points) : u_base exogène, coin socio-fiscal, SMIC."""
    mod = env.mod
    with G.configuration_active(env):
        u_base = float(ex.chomage_structurel.get(t, ex.chomage_structurel.iloc[-1]))
        if M8.SPEC["marche_travail"] != "ws":
            return dict(u_base=u_base, coin=0.0, smic=0.0, ustar=u_base)
        b_eff = mod.beta_ws() * (M8._par(ex, "ASYM_SALAIRES") if M8.SPEC.get("ustar_asymetrie", True) else 1.0)
        coin = M8.SIGMA_W * M8._niv(ex, "coin_socio_fiscal", t) / b_eff
        smic = M8._niv(ex, "smic_ws", t) / b_eff
    return dict(u_base=u_base, coin=coin, smic=smic, ustar=u_base + coin + smic)


def lg(x, y):
    return float(100 * np.log(x / y))


def indicateurs(env, a, b, exa, exb, t):
    """Écarts variante − référence, année t."""
    pa_a, pa_b = float(exa.population_active[t]), float(exb.population_active[t])
    ua, ub = ustar_composantes(env, exa, t), ustar_composantes(env, exb, t)
    us_a = 100 * (1 - float(a.emploi_structurel[t]) / pa_a)        # u* implicite de la trajectoire (contrôle)
    us_b = 100 * (1 - float(b.emploi_structurel[t]) / pa_b)
    gap_a, gap_b = float(a.chomage[t]) - us_a, float(b.chomage[t]) - us_b
    # emploi structurel : N* = PA (1 − u*/100) ; décomposition additive (PA à u* de référence, puis u* à PA de la variante)
    d_ns_pa = (pa_a - pa_b) * (1 - us_b / 100)
    d_ns_us = -pa_a * (ua["ustar"] - ub["ustar"]) / 100
    pn_a, pn_b = float(a.pib_nominal[t]), float(b.pib_nominal[t])
    x = dict(PIB_pct=lg(a.pib[t], b.pib[t]), emploi_k=float(a.emploi[t] - b.emploi[t]),
             chomage_pt=float(a.chomage[t] - b.chomage[t]), ustar_pt=us_a - us_b, gap_pt=gap_a - gap_b,
             ustar_base_pt=ua["u_base"] - ub["u_base"], ustar_coin_pt=ua["coin"] - ub["coin"], ustar_smic_pt=ua["smic"] - ub["smic"],
             ustar_controle_pt=(ua["ustar"] - ub["ustar"]) - (us_a - us_b),
             pa_k=pa_a - pa_b, nstar_k=float(a.emploi_structurel[t] - b.emploi_structurel[t]),
             nstar_pa_k=d_ns_pa, nstar_ustar_k=d_ns_us,
             prix_pct=lg(a.pc[t], b.pc[t]), salaire_reel_pct=lg(a.salaire[t] / a.pc[t], b.salaire[t] / b.pc[t]),
             px_pct=lg(a.px[t], b.px[t]),
             c_pct=lg(a.c[t], b.c[t]), x_pct=lg(a.x[t], b.x[t]), m_pct=lg(a.m[t], b.m[t]), fbcf_pct=lg(a.fbcf[t], b.fbcf[t]),
             solde_ext_pt=100 * (float(a.solde_exterieur[t]) / pn_a - float(b.solde_exterieur[t]) / pn_b),
             dette_pt=float(a.dette_pib[t] - b.dette_pib[t]), solde_pt=float(a.solde_pib[t] - b.solde_pib[t]),
             zdev_pib=100 * float(a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / float(b.pib[t]),
             pib_nominal_pct=lg(pn_a, pn_b), taux_epargne_pt=float(a.taux_epargne[t] - b.taux_epargne[t]))
    return x


def executer(conf, progs, reg=None, variante_env=None, annees=ANNEES, etiquette=None, garder=False):
    """Référence R2 centrale + programmes (effort de la référence imposé). Renvoie (lignes, trajectoires)."""
    env = G.Environnement.charger(conf, "part_constante")
    reg = reg or G.regime_central("R2", "centrale")
    r = G.simuler(env, reg, variante_env=variante_env)
    b = r["trajectoire"]
    exb = exogenes_programme(env, None, variante_env)
    rows, trajs = [], {"reference": b}
    for nom, pg in progs.items():
        a = G.simuler(env, reg, pg, effort_impose=r["effort"], variante_env=variante_env, ref_traj=b)["trajectoire"]
        exa = exogenes_programme(env, pg, variante_env)
        for t in annees:
            rows.append(dict(conf=etiquette or conf, programme=nom, annee=t, **indicateurs(env, a, b, exa, exb, t)))
        if garder:
            trajs[nom] = a
    return rows, trajs
