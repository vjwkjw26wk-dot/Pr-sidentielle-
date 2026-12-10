"""A3 — Estimations à l'appui des options du chantier A (données des équations M7 : panel 25 branches, comptes nationaux
annuels ; 1997-2019 hors Covid comme M7). Sortie : resultats/a3_estimations.md / .json

1. Investissement des branches : la cible de long terme suit-elle la production effective ou la production tendancielle
   (proxy de la production anticipée) ? Équation M7 augmentée d'un écart (tendance − effective)_{t−1} :
       Δln I = a_i + β0 Δln q + β1 Δln q_{t−1} + λ ln I_{t−1} + θk ln k_{t−1} + θq [ln q + θ_K (ln q̃ − ln q)]_{t−1}
   θ_K = coef(écart) / θq (méthode delta). Tendance q̃ : filtre HP (λ = 100) par branche — bilatéral, donc information
   « parfaite » sur la tendance (borne haute) — et variante unilatérale (récursive, information disponible en t − 1).
2. Consommation : (a) Campbell et Mankiw (1989) : Δln C = μ + λ_CM Δln RDBr, doubles moindres carrés, instruments
   retardés de 2 à 3 ans ; λ_CM = part du revenu des ménages « main-à-la-bouche » → 1 − λ_CM ≈ θ_C ;
   (b) équation M7 augmentée de l'écart (tendance HP − effectif) du revenu réel.
3. Importations : élasticité de long terme à la demande, libre (M7) et contrainte à 1 (homogénéité), avec tendance.
"""
import json, pathlib, sys
from commun import *
import statsmodels.api as sm
import m7_equations as E
import m7_series as S
from statsmodels.tsa.filters.hp_filter import hpfilter

D0, D1 = E.DEBUT, E.FIN
out, md = {}, ["# A3 — Estimations (chantier A, L2-02)", ""]


def hp_unilateral(x, lam=100.0, min_obs=8):
    """Tendance HP récursive : valeur en t estimée avec les seules données ≤ t."""
    x = x.dropna(); v = {}
    for i in range(len(x)):
        if i + 1 < min_obs:
            continue
        v[x.index[i]] = float(hpfilter(x.iloc[: i + 1].values, lamb=lam)[1][-1])
    return pd.Series(v)


def delta_ratio(r, a, b):
    """a/b et écart type par la méthode delta."""
    p, V = r.params, r.cov_params()
    g = np.array([1 / p[b], -p[a] / p[b] ** 2])
    v = g @ V.loc[[a, b], [a, b]].values @ g
    return float(p[a] / p[b]), float(np.sqrt(v))


# ---------------------------------------------------------------- 1. investissement
mod = env("p8").mod
d = E._prep_panel(mod.panel_cout, D0 - 3, D1)
for nom, fn in (("bilateral", lambda s: pd.Series(hpfilter(s.values, lamb=100)[1], index=s.index)),
                ("unilateral", hp_unilateral)):
    tr = []
    for b, g in mod.panel_cout.sort_values(["branche", "annee"]).groupby("branche"):
        lq = np.log(g.set_index("annee").q)
        lq = lq[lq.index <= D1]                       # pas d'information postérieure à l'échantillon d'estimation
        t_ = fn(lq)
        tr.append(pd.DataFrame({"branche": b, "annee": t_.index, "lqt": t_.values}))
    tr = pd.concat(tr)
    dd = d.merge(tr, on=["branche", "annee"], how="left").sort_values(["branche", "annee"])
    dd["ecart_1"] = (dd.lqt - dd.lq).groupby(dd.branche).shift(1)
    dd = dd[(dd.annee >= D0) & (dd.annee <= D1)]
    res = {}
    for spec_, cols in (("M7", ["dlq", "dlq_1", "li_1", "lk_1", "lq_1"]), ("M7 + écart", ["dlq", "dlq_1", "li_1", "lk_1", "lq_1", "ecart_1"])):
        X = pd.concat([dd[cols], pd.get_dummies(dd.branche, prefix="fe", drop_first=True, dtype=float)], axis=1)
        ok = X.notna().all(axis=1) & np.isfinite(dd.dli)
        r = sm.WLS(dd.dli[ok], sm.add_constant(X[ok]), weights=E._poids_branche(dd)[ok]).fit(cov_type="cluster", cov_kwds={"groups": dd.annee[ok]})
        res[spec_] = r
    r = res["M7 + écart"]
    th, se = delta_ratio(r, "ecart_1", "lq_1")
    out[f"investissement_{nom}"] = {"n": int(r.nobs), "theta_K": th, "se": se, "coef_ecart": float(r.params["ecart_1"]),
                                     "se_ecart": float(r.bse["ecart_1"]), "coef_lq_1": float(r.params["lq_1"]),
                                     "aic_M7": float(res["M7"].aic), "aic_augmente": float(r.aic),
                                     "r2_M7": float(res["M7"].rsquared), "r2_augmente": float(r.rsquared)}
    md += [f"## 1. Investissement des branches — tendance HP {nom}", "",
           f"n = {int(r.nobs)} ; coefficient de l'écart (tendance − effective) : {r.params['ecart_1']:.3f} ({r.bse['ecart_1']:.3f}) ; "
           f"θq = {r.params['lq_1']:.3f} ({r.bse['lq_1']:.3f}) ; **θ_K = {th:.2f} ± {se:.2f}** ; "
           f"AIC {res['M7'].aic:.1f} → {r.aic:.1f} ; R² {res['M7'].rsquared:.3f} → {r.rsquared:.3f}", ""]

# ---------------------------------------------------------------- 2. consommation
m = mod.macro
rdbr = np.log(m.rdb / m.p_c); lc = np.log(m.c)
dy, dc = rdbr.diff(), lc.diff()
Z = pd.DataFrame({"dy_2": dy.shift(2), "dy_3": dy.shift(3), "dc_2": dc.shift(2), "dc_3": dc.shift(3)})
ok = (m.index >= D0) & (m.index <= D1) & Z.notna().all(axis=1) & dy.notna()
st1 = sm.OLS(dy[ok], sm.add_constant(Z[ok])).fit()
F1 = float(st1.fvalue)
dyhat = st1.fittedvalues
X2 = sm.add_constant(pd.DataFrame({"dy": dyhat}))
st2 = sm.OLS(dc[ok], X2).fit()
# écarts types corrects du 2SLS : résidus calculés avec la variable endogène observée
u = dc[ok] - (st2.params["const"] + st2.params["dy"] * dy[ok])
s2 = float((u ** 2).sum() / (ok.sum() - 2))
XtX = np.linalg.inv(X2.T.values @ X2.values)
se_cm = float(np.sqrt(s2 * XtX[1, 1]))
lam_cm = float(st2.params["dy"])
ols_cm = sm.OLS(dc[ok], sm.add_constant(dy[ok])).fit()
out["consommation_campbell_mankiw"] = {"lambda": lam_cm, "se": se_cm, "F_premiere_etape": F1, "n": int(ok.sum()),
                                       "ols": float(ols_cm.params.iloc[1]), "periode": f"{D0}-{D1}"}
md += ["## 2. Consommation", "",
       f"(a) Campbell-Mankiw, 2SLS {D0}-{D1}, instruments Δy et Δc retardés de 2 et 3 ans : λ = {lam_cm:.2f} ({se_cm:.2f}), "
       f"F de première étape = {F1:.1f} (n = {int(ok.sum())}) ; MCO : {ols_cm.params.iloc[1]:.2f}. "
       "Instruments faibles si F < 10 : estimation non concluante sur données annuelles françaises seules.", ""]
tr_y = pd.Series(hpfilter(rdbr[rdbr.index <= D1].dropna().values, lamb=100)[1], index=rdbr[rdbr.index <= D1].dropna().index)
X = pd.DataFrame({"dlrdb": dy, "ecart_1": (lc - rdbr).shift(1), "ecart_rev_1": (tr_y - rdbr).shift(1)})
ok = (m.index >= D0) & (m.index <= D1) & X.notna().all(axis=1)
rc = E._ols(dc[ok], X[ok])
th_c, se_c = delta_ratio(rc, "ecart_rev_1", "ecart_1")
out["consommation_ecart_revenu"] = {"theta_C": -th_c, "se": se_c, "lambda": float(rc.params["ecart_1"]),
                                    "se_lambda": float(rc.bse["ecart_1"]), "coef": float(rc.params["ecart_rev_1"]),
                                    "se_coef": float(rc.bse["ecart_rev_1"])}
md += [f"(b) M7 + écart (tendance HP − effectif) du revenu réel : coefficient {rc.params['ecart_rev_1']:.3f} "
       f"({rc.bse['ecart_rev_1']:.3f}), λ = {rc.params['ecart_1']:.3f} ({rc.bse['ecart_1']:.3f}) ; θ_C implicite = "
       f"{-th_c:.2f} ± {se_c:.2f} (non identifié si λ n'est pas significatif).", ""]

# ---------------------------------------------------------------- 3. importations
Dp = E.demande_ponderee(m); lm, ld = np.log(m.m), np.log(Dp); lp = np.log(m.p_m / m.p_pib)
base = pd.DataFrame({"dld": ld.diff(), "dlprel": lp.diff(), "lm_1": lm.shift(1), "ld_1": ld.shift(1), "lprel_1": lp.shift(1), "t": m.index - 2010})
res_m = {}
for per in ((D0, D1), (D0, 2007), (2008, D1)):
    ok = (m.index >= per[0]) & (m.index <= per[1])
    r = E._ols(lm.diff()[ok], base[ok])
    el, se_el = delta_ratio(r, "ld_1", "lm_1")
    rc_ = E._ols(lm.diff()[ok], base[ok].assign(ecm_1=(lm - ld).shift(1)[ok]).drop(columns=["lm_1", "ld_1"]))
    wald = r.t_test("ld_1 + lm_1 = 0")
    res_m[f"{per[0]}-{per[1]}"] = {"elasticite_lt": -el, "se": se_el, "p_homogeneite": float(wald.pvalue),
                                   "lambda_contraint": float(rc_.params["ecm_1"]), "tendance_contraint_pct": float(-100 * rc_.params["t"] / rc_.params["ecm_1"]),
                                   "elasticite_prix_contraint": float(-rc_.params["lprel_1"] / rc_.params["ecm_1"]),
                                   "aic_libre": float(r.aic), "aic_contraint": float(rc_.aic)}
out["importations"] = res_m
md += ["## 3. Importations : élasticité de long terme à la demande", "", "| Période | libre (é.-t.) | p (élasticité = 1) | contrainte : λ, tendance %/an, élast.-prix | AIC libre / contraint |", "|---|---|---|---|---|"]
for k, v in res_m.items():
    md.append(f"| {k} | {v['elasticite_lt']:.2f} ({v['se']:.2f}) | {v['p_homogeneite']:.2f} | {v['lambda_contraint']:.2f}, {v['tendance_contraint_pct']:.2f}, {v['elasticite_prix_contraint']:.2f} | {v['aic_libre']:.1f} / {v['aic_contraint']:.1f} |")
md.append("")
(OUT / "a3_estimations.json").write_text(json.dumps(out, indent=1))
(OUT / "a3_estimations.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
