"""D3 — vitesse historique de résorption de l'écart de chômage (France), pour encadrer la vitesse de rappel de Z.
Données : Eurostat une_rt_q (France, 15-74 ans, CVS, trimestriel). Le chômage structurel n'est pas observé : trois
approximations (filtre HP λ = 1600, filtre HP λ = 10 000, moyenne mobile centrée de 10 ans). Estimation AR(1) de
l'écart annuel moyen g_t = a + ρ g_{t-1} ; demi-vie = ln 0,5 / ln ρ. [E] fragile : l'écart dépend de la tendance."""
import json, pathlib, numpy as np, pandas as pd
R = pathlib.Path(__file__).resolve().parents[3]
d = json.load(open(R / "data/raw/eurostat_une_rt_q_FR.json"))
t = d["dimension"]["time"]["category"]["index"]
s = pd.Series({k: d["value"].get(str(i)) for k, i in t.items()}).dropna().astype(float)
s.index = pd.PeriodIndex(s.index.str.replace("-", ""), freq="Q")
from statsmodels.tsa.filters.hp_filter import hpfilter
import statsmodels.api as sm
res = {}
tend = {"HP1600": hpfilter(s, 1600)[1], "HP10000": hpfilter(s, 10000)[1], "MM10ans": s.rolling(40, center=True, min_periods=20).mean()}
for nom, tr in tend.items():
    g = (s - tr).groupby(s.index.year).mean().dropna()
    y, x = g.iloc[1:].values, sm.add_constant(g.iloc[:-1].values)
    m = sm.OLS(y, x).fit(cov_type="HAC", cov_kwds={"maxlags": 1})
    rho, se = m.params[1], m.bse[1]
    res[nom] = {"rho": round(rho, 3), "se": round(se, 3), "demi_vie_ans": round(np.log(0.5) / np.log(rho), 1) if 0 < rho < 1 else None,
                "annees": f"{g.index[0]}-{g.index[-1]}", "n": len(y)}
out = pd.DataFrame(res).T
print(out.to_markdown())
(pathlib.Path(__file__).parent / "resultats/d3_vitesse_historique.md").write_text(__doc__ + "\n\n" + out.to_markdown())
