"""C2 — estimation de la pente de Phillips (W4 + chômage libre), Insee 1997-2024, MCO HAC(2). Sortie : resultats/c2_estimation.md"""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "src"))
import statsmodels.api as sm
import m19_salaires as W, m7_series as S
d = W.donnees(); d["u"] = S.macro().chomage.reindex(d.index)
L = ["# C2 — pente de Phillips sur données françaises (W4 + chômage libre, MCO, HAC 2)", "", "| période | chômage | γ (e.-t.) | λ_w (e.-t.) | β = γ/λ | n |", "|---|---|---|---|---|---|"]
for deb, fin in ((1997, 2019), (1997, 2024), (1998, 2019)):
    dd = d.loc[deb:fin].drop([2020, 2021], errors="ignore")
    for ux in ("ugap", "u"):
        X = sm.add_constant(dd[["dlpc", "dlprod", "ecm_c_1", ux]]).dropna()
        r = sm.OLS(dd.dlw.loc[X.index], X).fit(cov_type="HAC", cov_kwds={"maxlags": 2})
        L.append(f"| {deb}-{fin} | {ux} | {r.params[ux]:+.4f} ({r.bse[ux]:.4f}) | {r.params['ecm_c_1']:+.3f} ({r.bse['ecm_c_1']:.3f}) | {r.params[ux] / r.params['ecm_c_1']:+.4f} | {int(r.nobs)} |")
r5 = W.estimer(d, "W5 cible mixte (poids estimé)", 1998, 2019)
L += ["", f"W5 (cible mixte, 1998-2019) : tdc_1 = {r5.params['tdc_1']:+.3f} ({r5.bse['tdc_1']:.3f}) — non identifié"]
(pathlib.Path(__file__).parent / "resultats/c2_estimation.md").write_text("\n".join(L)); print("\n".join(L))
