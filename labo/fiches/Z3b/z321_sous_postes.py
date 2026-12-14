"""Arbitrage Z3b — sous-postes des « autres dépenses » (Eurostat gov_10a_main, APU, France, 1995-2024, via DBnomics) :
investissement (P51G), subventions (D3), autres transferts courants (D7), transferts en capital (D9), autres (D29, NP, D5).
Poids, élasticités 1997-2019 au PIB nominal et à des indices de prix (FBCF, PIB, consommation), stabilité des ratios."""
import sys, pathlib, json
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import numpy as np, pandas as pd, statsmodels.api as sm
import m7_series as S
OUT = pathlib.Path(__file__).parent / "resultats"
E = json.load(open(RAC / "data/raw/z3b/eurostat_gov_10a_main_FR.json"))
s = lambda k: pd.Series({int(a): float(v) for a, v in E[k].items() if v not in (None, "NA")})  # noqa: E731
P = pd.DataFrame({"investissement_P51G": s("P51G"), "subventions_D3": s("D3PAY"), "transferts_courants_D7": s("D7PAY"),
                  "transferts_capital_D9": s("D9PAY"), "autres_D29_NP_D5": s("D29PAY") + s("NP") + s("D5PAY")})
P["total_autres"] = P.sum(axis=1); P["TE"] = s("TE")
m = S.macro(); Y = m.pib_cp.reindex(P.index)
poids = pd.DataFrame({"Md_2024": P.loc[2024] / 1e3, "part_autres_%": 100 * P.loc[2024] / P.loc[2024, "total_autres"], "pts_PIB_2024": 100 * P.loc[2024] / Y[2024],
                      "ratio_moy_1997_2019": (100 * P.div(Y, axis=0)).loc[1997:2019].mean(), "ecart_type_ratio": (100 * P.div(Y, axis=0)).loc[1997:2019].std(),
                      "tendance_ratio_pt_an": [np.polyfit(range(23), (100 * P[c] / Y).loc[1997:2019].values, 1)[0] for c in P.columns]})
el = []
bases = {"PIB_nominal": Y, "prix_FBCF": m.p_fbcf, "prix_PIB": m.p_pib, "prix_conso": m.p_c, "PIB_reel": m.pib}
for k in P.columns:
    for nb, x in bases.items():
        d = pd.DataFrame({"y": np.log(P[k]).diff(), "x": np.log(x.reindex(P.index)).diff()}).loc[1997:2019].dropna()
        r = sm.OLS(d.y, sm.add_constant(d.x)).fit(cov_type="HAC", cov_kwds={"maxlags": 1})
        el.append({"poste": k, "base": nb, "elasticite": r.params["x"], "se": r.bse["x"], "r2": r.rsquared})
    # élasticité au PIB réel à prix donnés (le cœur de la question : les dépenses suivent-elles le volume d'activité ?)
    d = pd.DataFrame({"y": np.log(P[k]).diff() - np.log(m.p_pib.reindex(P.index)).diff(), "x": np.log(m.pib.reindex(P.index)).diff()}).loc[1997:2019].dropna()
    r = sm.OLS(d.y, sm.add_constant(d.x)).fit(cov_type="HAC", cov_kwds={"maxlags": 1})
    el.append({"poste": k, "base": "volume_deflate_PIB_sur_PIB_reel", "elasticite": r.params["x"], "se": r.bse["x"], "r2": r.rsquared})
EL = pd.DataFrame(el)
poids.to_csv(OUT / "z321_poids.csv"); EL.to_csv(OUT / "z321_elasticites.csv", index=False); (100 * P.div(Y, axis=0)).to_csv(OUT / "z321_ratios.csv")
pd.set_option("display.width", 200); print(poids.round(2)); print(EL.pivot_table(index="poste", columns="base", values="elasticite").round(2))
print(EL.pivot_table(index="poste", columns="base", values="se").round(2))
