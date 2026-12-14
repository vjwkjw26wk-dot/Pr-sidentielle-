"""Mandat complémentaire Z — rétrosimulation dynamique du bloc prix-salaires (agrégé marchand), 2000-2019.
Le moteur M8 démarre en 2023 (calé sur 2023-2025) : une rétrosimulation intégrale n'est pas possible. On simule donc
dynamiquement le bloc salaires → CSU → prix de VA → prix à la consommation, avec les formes et les pentes du modèle
(indexation 0,528, rappel salarial −0,137, transmission CSU 0,670, rappel prix −0,117) ; seules les constantes sont
estimées (1997-2019) pour chaque jeu (γ, κ). Exogènes observées : chômage, NAWRU AMECO, productivité, prix
d'importation, écart de production AMECO. Indicateurs : erreur moyenne et quadratique sur inflation, salaires
nominaux et réels, par période (2000-2007, 2008-2014 ralentissement, 2013-2019 désinflation)."""
import sys, pathlib, json
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import numpy as np, pandas as pd
import m7_series as S
OUT = pathlib.Path(__file__).parent / "resultats"
j = json.load(open(RAC / "data/raw/dbnomics_AMECO_AVGDGP_FRA.1.0.0.0.AVGDGP.json"))["series"]["docs"][0]
gap = pd.Series([float(v) if v not in (None, "NA") else np.nan for v in j["value"]], index=[int(x) for x in j["period"]])
a = pd.read_csv(RAC / "data/raw/ameco_nawru_chomage.csv"); nawru = a[(a.pays == "FRA") & (a["var"] == "ZNAWRU")].set_index("annee").valeur
m = S.macro(); p = S.panel_branches()
g = p.groupby("annee")[["va_cp", "q", "wb", "ns", "n"]].sum(min_count=1)
D = pd.DataFrame({"lw": np.log(g.wb / g.ns), "lprod": np.log(g.q / g.n), "lpva": np.log(g.va_cp / g.q),
                  "lpc": np.log(m.p_c), "lpm": np.log(m.p_m), "u": m.chomage, "us": nawru, "gap": gap}).loc[1995:2019]
D["lclu"] = D.lw - D.lprod
IDX, LW, TR, LP = 0.528, -0.137, 0.670, -0.117
def constantes(gam, kap):
    """Constantes estimées 1997-2019 sur les équations, pentes imposées."""
    dl = D.diff(); l1 = D.shift(1)
    cw = (dl.lw - IDX * dl.lpc - 0.004 * dl.lprod - gam * (l1.u - D.us) - LW * (l1.lw - l1.lpc - l1.lprod)).loc[1997:2019].mean()
    cp = (dl.lpva - TR * dl.lclu - LP * (l1.lpva - l1.lclu) - kap * l1.gap / 100).loc[1997:2019].mean()
    X = pd.DataFrame({"dpva": dl.lpva, "dpm": dl.lpm}).loc[1997:2019]
    import statsmodels.api as sm
    rc = sm.OLS(dl.lpc.loc[1997:2019], sm.add_constant(X)).fit()
    return cw, cp, rc.params
def simuler(gam, kap, deb, fin):
    cw, cp, rc = constantes(gam, kap)
    s = D.copy()
    for t in range(deb, fin + 1):
        dlw = cw + IDX * (s.lpc[t] - s.lpc[t - 1] if t > deb else D.lpc[t] - D.lpc[t - 1]) + 0.004 * (D.lprod[t] - D.lprod[t - 1]) \
              + gam * (D.u[t - 1] - D.us[t]) + LW * (s.lw[t - 1] - s.lpc[t - 1] - D.lprod[t - 1])
        # résolution simultanée simple : 3 itérations point fixe sur l'année t
        lpc_t = s.lpc[t - 1] + (D.lpc[t] - D.lpc[t - 1])
        for _ in range(5):
            lw_t = s.lw[t - 1] + cw + IDX * (lpc_t - s.lpc[t - 1]) + 0.004 * (D.lprod[t] - D.lprod[t - 1]) \
                   + gam * (D.u[t - 1] - D.us[t]) + LW * (s.lw[t - 1] - s.lpc[t - 1] - D.lprod[t - 1])
            lclu_t = lw_t - D.lprod[t]
            lpva_t = s.lpva[t - 1] + cp + TR * (lclu_t - (s.lw[t - 1] - D.lprod[t - 1])) + LP * (s.lpva[t - 1] - (s.lw[t - 1] - D.lprod[t - 1])) + kap * D.gap[t - 1] / 100
            lpc_t = s.lpc[t - 1] + rc["const"] + rc["dpva"] * (lpva_t - s.lpva[t - 1]) + rc["dpm"] * (D.lpm[t] - D.lpm[t - 1])
        s.loc[t, ["lw", "lpva", "lpc"]] = [lw_t, lpva_t, lpc_t]
    return s.loc[deb:fin]
rows = []
for gam in (-0.0025, -0.0040, -0.0066, -0.0100):
    for kap in (0.10, 0.20):
        for deb, fin, nom in ((2000, 2019, "2000-2019"), (2000, 2007, "2000-2007"), (2008, 2014, "2008-2014 ralentissement"), (2013, 2019, "2013-2019 désinflation")):
            s = simuler(gam, kap, deb, fin); o = D.loc[deb:fin]
            e_inf = 100 * (s.lpc.diff() - o.lpc.diff()).dropna(); e_w = 100 * (s.lw - o.lw); e_wr = 100 * ((s.lw - s.lpc) - (o.lw - o.lpc))
            inf_s = 100 * s.lpc.diff().iloc[1:].mean(); inf_o = 100 * o.lpc.diff().iloc[1:].mean()
            rows.append({"gamma": gam, "kappa": kap, "periode": nom, "inflation_moy_sim": inf_s, "inflation_moy_obs": inf_o,
                         "rmse_inflation": float(np.sqrt((e_inf ** 2).mean())), "erreur_salaire_nominal_fin_%": float(e_w.iloc[-1]),
                         "rmse_salaire_nominal": float(np.sqrt((e_w ** 2).mean())), "erreur_salaire_reel_fin_%": float(e_wr.iloc[-1]),
                         "rmse_salaire_reel": float(np.sqrt((e_wr ** 2).mean()))})
R = pd.DataFrame(rows); R.to_csv(OUT / "z107_retrosimulation.csv", index=False)
pd.set_option("display.width", 220); print(R.round(2).to_string(index=False))
