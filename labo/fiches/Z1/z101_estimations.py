"""Étape 1 du mandat Z (14 déc. 2026) — estimation des relations prix-salaires sur données françaises.
Données locales : panel 25 branches marchandes (comptes nationaux Insee, 1995-2025), séries macro (1980-2025),
écart de production et NAWRU AMECO (Commission européenne). Moindres carrés ; erreurs robustes (HAC) ou groupées par
année pour le panel. Années 2020-2022 (crise sanitaire, choc énergétique) traitées par indicatrices. Expérimental."""
import sys, pathlib, json
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import numpy as np, pandas as pd, statsmodels.api as sm
import m7_series as S
import m7_equations as EQ
OUT = pathlib.Path(__file__).parent / "resultats"
j = json.load(open(RAC / "data/raw/dbnomics_AMECO_AVGDGP_FRA.1.0.0.0.AVGDGP.json"))["series"]["docs"][0]
gap = pd.Series([float(v) if v not in (None, "NA") else np.nan for v in j["value"]], index=[int(x) for x in j["period"]])
a = pd.read_csv(RAC / "data/raw/ameco_nawru_chomage.csv"); a = a[(a.pays == "FRA") & (a["var"] == "ZNAWRU")]
nawru = a.set_index("annee").valeur
m = S.macro(); p = S.panel_branches()
IND = set(S.TUC_BRANCHE)
res = []

def ols(y, X, nom, groupes=None, hac=True):
    ok = y.notna() & X.notna().all(axis=1)
    Xc = sm.add_constant(X[ok])
    r = (sm.OLS(y[ok], Xc).fit(cov_type="cluster", cov_kwds={"groups": groupes[ok]}) if groupes is not None
         else sm.OLS(y[ok], Xc).fit(cov_type="HAC", cov_kwds={"maxlags": 1}) if hac else sm.OLS(y[ok], Xc).fit())
    for k in r.params.index:
        if k.startswith(("fe_", "d20")) or k == "const":
            continue
        res.append({"equation": nom, "variable": k, "coef": r.params[k], "se": r.bse[k], "t": r.tvalues[k],
                    "n": int(r.nobs), "periode": f"{int(y[ok].index.min() if groupes is None else groupes[ok].min())}-"
                                                  f"{int(y[ok].index.max() if groupes is None else groupes[ok].max())}", "r2": r.rsquared})
    return r

# ---- A. Prix de la VA : panel de branches, équation actuelle + écart de production (AMECO, t−1)
d = EQ._prep_panel(p, 1996, 2025)
d["gap_1"] = d.annee.map(gap.shift(1))
d["ind"] = d.branche.isin(IND).astype(float)
for yy in (2020, 2021, 2022):
    d[f"d{yy}"] = (d.annee == yy).astype(float)
fe = pd.get_dummies(d.branche, prefix="fe", drop_first=True, dtype=float)
base = pd.DataFrame({"dlclu": d.dlclu, "dlq": d.dlq, "ecm_1": d.lpva_1 - d.lclu_1})
dums = d[["d2020", "d2021", "d2022"]]
for nom, deb, fin, extra in (("prix_VA_actuelle_1997_2019", 1997, 2019, []),
                             ("prix_VA_gap_1997_2019", 1997, 2019, ["gap"]),
                             ("prix_VA_gap_1997_2025", 1997, 2025, ["gap"]),
                             ("prix_VA_gap_1997_2007", 1997, 2007, ["gap"]),
                             ("prix_VA_gap_2008_2019", 2008, 2019, ["gap"]),
                             ("prix_VA_gap_horsind_vs_ind_1997_2019", 1997, 2019, ["split"])):
    s = (d.annee >= deb) & (d.annee <= fin)
    X = base.copy()
    if "gap" in extra:
        X["gap_1"] = d.gap_1 / 100
    if "split" in extra:
        X["gap_1_horsind"] = d.gap_1 / 100 * (1 - d.ind); X["gap_1_ind"] = d.gap_1 / 100 * d.ind
    if fin > 2019:
        X = pd.concat([X, dums], axis=1)
    X = pd.concat([X, fe], axis=1)[s]
    ols(d.dlpva[s], X, nom, groupes=d.annee[s])

# ---- B. Déflateur de la consommation : transmission VA marchande, prix d'importation, écart
g = p.groupby("annee")[["va_cp", "q", "wb", "ns", "n"]].sum(min_count=1)
lpva = np.log(g.va_cp / g.q); lw = np.log(g.wb / g.ns); lprod = np.log(g.q / g.n)
lpc = np.log(m.p_c); lpm = np.log(m.p_m)
D = pd.DataFrame({"dlpc": lpc.diff(), "dlpva": lpva.diff(), "dlpm": lpm.diff(), "gap_1": gap.shift(1) / 100,
                  "dlpc_1": lpc.diff().shift(1)}).loc[1997:2025]
for yy in (2020, 2021, 2022):
    D[f"d{yy}"] = (D.index == yy).astype(float)
ols(D.dlpc.loc[:2019], D.loc[:2019, ["dlpva", "dlpm", "gap_1"]], "prix_conso_1997_2019")
ols(D.dlpc.loc[:2019], D.loc[:2019, ["dlpc_1", "gap_1"]], "phillips_hybride_conso_1997_2019")
ols(D.dlpc, D[["dlpc_1", "gap_1", "dlpm", "d2020", "d2021", "d2022"]], "phillips_hybride_conso_1997_2025")

# ---- C. Salaires par tête (marchand) : spécification actuelle et écart de chômage au NAWRU
W = pd.DataFrame({"dlw": lw.diff(), "dlpc": lpc.diff(), "dlprod": lprod.diff(), "ecm_c_1": (lw - lpc - lprod).shift(1),
                  "ecm_va_1": (lw - lpva - lprod).shift(1), "ugap": (m.chomage - nawru.reindex(m.index)),
                  "u": m.chomage, "du": m.chomage.diff(), "dlpc_1": lpc.diff().shift(1)}).loc[1997:2025]
for yy in (2020, 2021, 2022):
    W[f"d{yy}"] = (W.index == yy).astype(float)
W["ugap_pos"] = W.ugap.clip(lower=0); W["ugap_neg"] = W.ugap.clip(upper=0)
for nom, cols, fin in (("salaire_cible_conso_ugapNAWRU_1997_2019", ["dlpc", "dlprod", "ecm_c_1", "ugap"], 2019),
                       ("salaire_cible_conso_ugapNAWRU_1997_2025", ["dlpc", "dlprod", "ecm_c_1", "ugap", "d2020", "d2021", "d2022"], 2025),
                       ("salaire_cible_va_ugapNAWRU_1997_2019", ["dlpc", "dlprod", "ecm_va_1", "ugap"], 2019),
                       ("salaire_asymetrie_1997_2025", ["dlpc", "dlprod", "ecm_c_1", "ugap_pos", "ugap_neg", "d2020", "d2021", "d2022"], 2025),
                       ("salaire_niveau_u_1997_2025", ["dlpc", "dlprod", "ecm_c_1", "u", "d2020", "d2021", "d2022"], 2025),
                       ("salaire_du_1997_2025", ["dlpc", "dlprod", "ecm_c_1", "du", "d2020", "d2021", "d2022"], 2025),
                       ("salaire_reel_phillips_1997_2025", ["dlpc_1", "ugap", "dlprod", "d2020", "d2021", "d2022"], 2025)):
    ols(W.dlw.loc[:fin], W.loc[:fin, cols], nom)
R = pd.DataFrame(res); R.to_csv(OUT / "z101_estimations.csv", index=False)
pd.set_option("display.width", 200)
print(R[~R.variable.str.startswith("ecm")].round(4).to_string(index=False))
print(R[R.variable.str.startswith("ecm")].round(4).to_string(index=False))
