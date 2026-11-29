"""Refonte v2 — test empirique d'un effet de richesse dans la consommation des ménages (priorité « patrimoine »).
Données : patrimoine financier net des ménages (Eurostat nasa_10_f_bs, S14_S15, BF90, 1995-2025, téléchargé dans
/tmp/work/pat.json) ; consommation, revenu disponible et prix des comptes utilisés par M7. Équation de M7 augmentée :
  Δln C = a + b Δln RDBr + λ (ln C − ln RDBr)_{t−1} + μ ln(W/RDB)_{t−1}  (1996-2019, MCO)
Critère d'intégration : μ significatif (|t| > 2), de signe positif, et propension de long terme à consommer la richesse
(−μ/λ) dans la fourchette de la littérature (0,01-0,05 par euro, soit une semi-élasticité de 0,05-0,25)."""
import json, pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd, statsmodels.api as sm
import m23_regimes as G

d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/work/pat.json"))
ti = d["dimension"]["time"]["category"]["index"]; fp = d["dimension"]["finpos"]["category"]["index"]
n_t = len(ti)
W = pd.Series({int(t): d["value"].get(str(fp.get("ASS", 0) * n_t + i), np.nan) for t, i in ti.items()}).dropna()
if W.empty or W.isna().all():
    W = pd.Series({int(t): v for t, v in zip(sorted(ti, key=ti.get), [d["value"][k] for k in sorted(d["value"], key=int)])})
env = G.Environnement.charger("p5", "part_constante"); m = env.mod.macro
C = m.c
RDB = env.mod.men.rdb if hasattr(env.mod.men, "rdb") else None
pc = m.p_c
df = pd.DataFrame({"C": C, "RDB": RDB, "pc": pc, "W": W}).dropna()
df["lc"] = np.log(df.C); df["ly"] = np.log(df.RDB / df.pc); df["lw"] = np.log(df.W / df.RDB)
X = pd.DataFrame({"dly": df.ly.diff(), "ecart_1": (df.lc - df.ly).shift(), "lw_1": df.lw.shift()})
y = df.lc.diff()
s = (X.index >= 1996) & (X.index <= 2019)
res = sm.OLS(y[s], sm.add_constant(X[s])).fit()
print(res.summary().tables[1])
lam, mu = res.params["ecart_1"], res.params["lw_1"]
print(f"semi-élasticité de long terme de C à ln(W/RDB) : {-mu / lam:.3f} ; t(μ) = {res.tvalues['lw_1']:.2f} ; n = {int(res.nobs)}")
out = pathlib.Path(__file__).parent / "resultats"; out.mkdir(exist_ok=True)
json.dump({"params": res.params.to_dict(), "t": res.tvalues.to_dict(), "nobs": int(res.nobs),
           "semi_elasticite_lt": float(-mu / lam)}, open(out / "patrimoine_consommation.json", "w"), indent=1)
