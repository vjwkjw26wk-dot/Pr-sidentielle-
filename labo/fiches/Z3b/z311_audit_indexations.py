"""Mandat Z3 bis (14 déc. 2026) — audit des règles d'indexation des dépenses publiques.
Données : comptes des APU du modèle (Insee, 1995-2025 : te, d1pay, p3, d62pay, d41pay, p51g, d632pay), COFOG 2023
(Eurostat, vieillesse), séries macro et panel de branches (salaire marchand par tête). Sorties : poids dans l'année de
base, ratios au PIB historiques, élasticités de chaque poste au PIB nominal et aux prix (1997-2019), test de la règle du
salaire public par tête (prix t−1 + dérive) contre un rattrapage sur le salaire privé."""
import sys, pathlib, json
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import numpy as np, pandas as pd, statsmodels.api as sm
import m7_series as S, m23_regimes as G
OUT = pathlib.Path(__file__).parent / "resultats"
env = G.Environnement.charger("pG2", "part_constante"); mod = env.mod; a = mod.apu.copy(); m = S.macro(); B = mod.B
P = pd.DataFrame({"remunerations_publiques": a.d1pay, "conso_publique_hors_remun": a.p3 - a.d1pay, "prestations_especes": a.d62pay,
                  "investissement_public": a.p51g, "autres_hors_investissement": a.te - a.p3 - a.d62pay - a.d41pay - a.p51g,
                  "interets": a.d41pay, "total": a.te})
Y = m.pib_cp.reindex(P.index)
poids = pd.DataFrame({"Md_EUR_base": P.loc[B] / 1e3, "part_depenses_%": 100 * P.loc[B] / P.loc[B, "total"], "pts_PIB_base": 100 * P.loc[B] / Y[B]})
j = json.load(open(RAC / "data/raw/eurostat_gov_10a_exp_FR_cofog_2023.json")); v = j["value"]
cof = list(j["dimension"]["cofog99"]["category"]["index"]); it = list(j["dimension"]["na_item"]["category"]["index"])
te = lambda c: float(v.get(str(cof.index(c) * len(it) + it.index("TE")), np.nan))  # noqa: E731
cofog = pd.Series({"total": te("TOTAL"), "protection_sociale": te("GF10"), "vieillesse": te("GF1002"), "maladie_invalidite": te("GF1001"),
                   "famille": te("GF1004"), "logement": te("GF1006"), "exclusion": te("GF1007")}) / 1e3
ratios = (100 * P.div(Y, axis=0)).loc[1995:2025]
# élasticités 1997-2019 : Δln poste = c + β Δln(base)
pc = m.p_c; g = pd.DataFrame()
el = []
for k in P.columns:
    for nom, base in (("PIB_nominal", Y), ("prix_conso", pc), ("prix_conso_t-1", pc.shift(1))):
        d = pd.DataFrame({"y": np.log(P[k]).diff(), "x": np.log(base).diff()}).loc[1997:2019].dropna()
        r = sm.OLS(d.y, sm.add_constant(d.x)).fit()
        el.append({"poste": k, "base": nom, "elasticite": r.params["x"], "se": r.bse["x"], "constante_%": 100 * r.params["const"], "r2": r.rsquared,
                   "ecart_type_ratio_PIB": float(ratios[k].loc[1997:2019].std()), "tendance_ratio_pts_par_an": float(np.polyfit(range(23), ratios[k].loc[1997:2019].values, 1)[0])})
EL = pd.DataFrame(el)
# salaire public par tête (rémunérations APU / emploi non marchand) contre règle actuelle et rattrapage privé
nm = mod.emp.emploi - sum(mod.hist[b].n for b in mod.BR); wp = a.d1pay / nm
pb = S.panel_branches(); gg = pb.groupby("annee")[["wb", "ns"]].sum(); wpriv = gg.wb / gg.ns
W = pd.DataFrame({"dwp": np.log(wp).diff(), "dpc_1": np.log(pc).diff().shift(1), "dpc": np.log(pc).diff(), "dwpriv": np.log(wpriv).diff(),
                  "dwpriv_1": np.log(wpriv).diff().shift(1), "ecart_1": (np.log(wp) - np.log(wpriv)).shift(1)}).loc[1997:2019].dropna()
sal = []
for nom, X in (("regle_actuelle_prix_t-1", ["dpc_1"]), ("prix_t", ["dpc"]), ("prive_t", ["dwpriv"]), ("prix_t-1_et_prive_t-1", ["dpc_1", "dwpriv_1"]),
               ("prix_t-1_rattrapage", ["dpc_1", "ecart_1"])):
    r = sm.OLS(W.dwp, sm.add_constant(W[X])).fit(cov_type="HAC", cov_kwds={"maxlags": 1})
    sal.append({"specification": nom, **{f"coef_{k}": r.params[k] for k in X}, **{f"se_{k}": r.bse[k] for k in X}, "constante_%": 100 * r.params["const"], "r2": r.rsquared, "n": int(r.nobs)})
SAL = pd.DataFrame(sal)
reel = pd.DataFrame({"salaire_public_reel_croissance_%": 100 * (np.log(wp).diff() - np.log(pc).diff().shift(1)),
                     "salaire_prive_reel_croissance_%": 100 * (np.log(wpriv).diff() - np.log(pc).diff())}).loc[1997:2025]
for nomf, df in (("poids", poids), ("cofog_2023", cofog.to_frame("Md_EUR")), ("ratios_PIB", ratios), ("elasticites", EL), ("salaire_public", SAL), ("salaires_reels", reel)):
    df.to_csv(OUT / f"z311_{nomf}.csv")
pd.set_option("display.width", 220)
print(poids.round(1)); print(cofog.round(1)); print(ratios.loc[[1995, 2000, 2007, 2012, 2019, 2022, 2025]].round(2))
print(EL.round(3).to_string(index=False)); print(SAL.round(3).to_string(index=False))
print(reel.describe().round(2))
