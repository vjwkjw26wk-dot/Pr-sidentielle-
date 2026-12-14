"""Mandat complémentaire Z (14 déc. 2026) — paramètre A (sensibilité des salaires au chômage) : identification
sur données trimestrielles à structure constante. Sources (DBnomics, Insee/Dares) : indice du salaire mensuel de base
ACEMO ensemble hors agriculture (bases 2008T4 et 2017T2 chaînées), IPC ensemble et inflation sous-jacente (mensuels,
moyenne trimestrielle), taux de chômage BIT France hors Mayotte (CVS) ; NAWRU AMECO (annuel, interpolé).
Comparaison des unités : coefficient trimestriel (q/q), annualisé (×4 si le chômage persiste) et glissement annuel."""
import sys, pathlib, json
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import numpy as np, pandas as pd, statsmodels.api as sm
import m7_series as S
D = RAC / "data/raw/z1"; OUT = pathlib.Path(__file__).parent / "resultats"
def ser(k):
    j = json.load(open(D / f"{k}.json")); return pd.Series([np.nan if v in (None, "NA") else float(v) for v in j["value"]], index=j["period"])
def trim(s):  # mensuel → trimestriel (moyenne)
    s.index = pd.PeriodIndex(s.index, freq="M"); return s.groupby(s.index.asfreq("Q")).mean()
def tq(s):
    s.index = pd.PeriodIndex(s.index, freq="Q"); return s
smb8, smb17 = tq(ser("smb_2008")), tq(ser("smb_2017"))
smb = pd.concat([smb8.loc[:"2017Q1"] * smb17["2017Q2"] / smb8["2017Q2"], smb17]).sort_index()
ipc, sj = trim(ser("ipc")), trim(ser("ipc_sj")); u = tq(ser("chomage"))
a = pd.read_csv(RAC / "data/raw/ameco_nawru_chomage.csv"); a = a[(a.pays == "FRA") & (a["var"] == "ZNAWRU")].set_index("annee").valeur
nawru = pd.Series({p: np.interp(p.year + (p.quarter - 2.5) / 4, a.index.values, a.values) for p in u.index})
d = pd.DataFrame({"lw": np.log(smb), "lp": np.log(ipc), "lsj": np.log(sj), "u": u, "ugap": u - nawru}).dropna(subset=["u"])
d["dw"] = 100 * d.lw.diff(); d["dp_1"] = 100 * d.lp.diff().shift(1); d["dsj_1"] = 100 * d.lsj.diff().shift(1)
d["dw4"] = 100 * d.lw.diff(4); d["dp4_1"] = 100 * d.lp.diff(4).shift(1)
for k in (1, 2, 4):
    d[f"u_{k}"] = d.u.shift(k); d[f"ugap_{k}"] = d.ugap.shift(k)
d["u_moy4"] = d.u.shift(1).rolling(4).mean()
d["covid"] = ((d.index >= pd.Period("2020Q1", "Q")) & (d.index <= pd.Period("2021Q4", "Q"))).astype(float)
d["choc22"] = ((d.index >= pd.Period("2022Q1", "Q")) & (d.index <= pd.Period("2023Q4", "Q"))).astype(float)
res = []
def est(nom, y, X, deb, fin, lags=1, unite="trimestrielle"):
    s = d.loc[pd.Period(deb, "Q"):pd.Period(fin, "Q")]; s = s[[y] + X].dropna()
    r = sm.OLS(s[y], sm.add_constant(s[X])).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    for k in X:
        if k in ("covid", "choc22"):
            continue
        f = 4 if (unite == "trimestrielle" and k.startswith(("u", "ugap"))) else 1
        res.append({"equation": nom, "variable": k, "coef": r.params[k], "se": r.bse[k], "t": r.tvalues[k],
                    "unite": unite, "coef_annuel_equivalent": r.params[k] * f, "periode": f"{s.index.min()}-{s.index.max()}", "n": int(r.nobs), "r2": r.rsquared})
# 1. Forme Insee (q/q, chômage en niveau), périodes
for deb, fin in (("1999Q2", "2019Q4"), ("1999Q2", "2008Q4"), ("2009Q1", "2019Q4"), ("1999Q2", "2025Q4")):
    X = ["dp_1", "u_1"] + (["covid", "choc22"] if fin > "2019Q4" else [])
    est(f"qq_u_{deb}_{fin}", "dw", X, deb, fin)
# 2. Écart au NAWRU, retards
for X, nom in ((["dp_1", "ugap_1"], "qq_ugap1"), (["dp_1", "ugap_4"], "qq_ugap4"), (["dp_1", "u_moy4"], "qq_umoy4"),
               (["dsj_1", "u_1"], "qq_sousjacente_u1")):
    est(nom, "dw", X, "1999Q2", "2019Q4")
# 3. Glissement annuel (unités directement annuelles), avec et sans inflation passée
est("ga_u1", "dw4", ["dp4_1", "u_1"], "2000Q2", "2019Q4", lags=4, unite="annuelle")
est("ga_ugap1", "dw4", ["dp4_1", "ugap_1"], "2000Q2", "2019Q4", lags=4, unite="annuelle")
est("ga_u1_2000_2025", "dw4", ["dp4_1", "u_1", "covid", "choc22"], "2000Q2", "2025Q4", lags=4, unite="annuelle")
R = pd.DataFrame(res)
# 4. Stabilité : fenêtres glissantes de 40 trimestres (forme Insee)
roll = []
for fin in pd.period_range("2009Q1", "2019Q4", freq="Q"):
    s = d.loc[fin - 39:fin, ["dw", "dp_1", "u_1"]].dropna()
    if len(s) >= 36:
        r = sm.OLS(s.dw, sm.add_constant(s[["dp_1", "u_1"]])).fit()
        roll.append({"fin": str(fin), "gamma_q": r.params["u_1"], "se": r.bse["u_1"], "indexation": r.params["dp_1"]})
RL = pd.DataFrame(roll)
# 5. Comparaison annuelle des mesures : SMB, SMPT marchand (panel), CSU — même spécification, 2000-2019
p = S.panel_branches(); g = p.groupby("annee")[["va_cp", "q", "wb", "ns", "n"]].sum(min_count=1); m = S.macro()
A = pd.DataFrame({"smb": np.log(smb.groupby(smb.index.year).mean()), "smpt": np.log(g.wb / g.ns), "csu": np.log(g.wb / g.ns * g.n / g.q),
                  "lp": np.log(m.p_c), "u": m.chomage}).loc[1999:2024]
comp = []
for k in ("smb", "smpt", "csu"):
    y = 100 * A[k].diff(); X = pd.DataFrame({"dp_1": 100 * A.lp.diff().shift(1), "u_1": A.u.shift(1)})
    s = pd.concat([y.rename("y"), X], axis=1).loc[2001:2019].dropna()
    r = sm.OLS(s.y, sm.add_constant(s[["dp_1", "u_1"]])).fit(cov_type="HAC", cov_kwds={"maxlags": 1})
    comp.append({"mesure": k, "gamma_annuel": r.params["u_1"], "se": r.bse["u_1"], "indexation": r.params["dp_1"], "n": int(r.nobs)})
C = pd.DataFrame(comp)
R.to_csv(OUT / "z104_trimestriel.csv", index=False); RL.to_csv(OUT / "z104_glissant.csv", index=False); C.to_csv(OUT / "z104_mesures_annuelles.csv", index=False)
pd.set_option("display.width", 220)
print(R.round(3).to_string(index=False)); print(C.round(3).to_string(index=False))
print(RL.iloc[::8].round(3).to_string(index=False))
