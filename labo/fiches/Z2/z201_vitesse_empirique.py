"""Mandat Z2 (14 déc. 2026) — vitesse empirique de retour du chômage vers son niveau structurel, France.
Écart g = u − u* avec trois proxys de u* : NAWRU AMECO (Commission), filtre HP (λ = 100, annuel ; 1600 trimestriel),
moyenne mobile centrée de 11 ans. Modèle AR(1) (et AR(2)) sur g ; demi-vie = ln 0,5 / ln ρ. Périodes : 1985-2019,
1999-2019, 1985-2025 (avec indicatrices 2020-2021). Données : chômage BIT (Insee, annuel du modèle ; trimestriel CVS)."""
import sys, pathlib, json
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import numpy as np, pandas as pd, statsmodels.api as sm
from statsmodels.tsa.filters.hp_filter import hpfilter
import m7_series as S
OUT = pathlib.Path(__file__).parent / "resultats"
m = S.macro(); u = m.chomage.loc[1975:2025].dropna()
a = pd.read_csv(RAC / "data/raw/ameco_nawru_chomage.csv"); nawru = a[(a.pays == "FRA") & (a["var"] == "ZNAWRU")].set_index("annee").valeur
_, hp = hpfilter(u, lamb=100)
mm = u.rolling(11, center=True, min_periods=6).mean()
G = {"NAWRU_AMECO": u - nawru.reindex(u.index), "HP_100": u - hp, "moyenne_11ans": u - mm}
j = json.load(open(RAC / "data/raw/z1/chomage.json"))
uq = pd.Series([float(v) if v not in (None, "NA") else np.nan for v in j["value"]], index=pd.PeriodIndex(j["period"], freq="Q")).dropna()
_, hpq = hpfilter(uq, lamb=1600)
nq = pd.Series({p: np.interp(p.year + (p.quarter - 2.5) / 4, nawru.index.values, nawru.values) for p in uq.index})
rows = []
def ar(g, nom, deb, fin, freq="A", dums=()):
    s = g.loc[deb:fin].dropna(); d = pd.DataFrame({"g": s, "g1": s.shift(1), "g2": s.shift(2)})
    for y in dums:
        d[f"d{y}"] = (d.index == y).astype(float) if freq == "A" else np.array([p.year == y for p in d.index], float)
    d = d.dropna()
    X = ["g1"] + [c for c in d if c.startswith("d")]
    r1 = sm.OLS(d.g, sm.add_constant(d[X])).fit(cov_type="HAC", cov_kwds={"maxlags": 1 if freq == "A" else 4})
    r2 = sm.OLS(d.g, sm.add_constant(d[["g1", "g2"] + X[1:]])).fit()
    rho = r1.params["g1"]; per = 1 if freq == "A" else 4
    hl = np.log(0.5) / np.log(rho) / per if 0 < rho < 1 else np.nan
    lo, hi = rho - 1.96 * r1.bse["g1"], min(rho + 1.96 * r1.bse["g1"], 0.999)
    rows.append({"proxy_ustar": nom, "frequence": freq, "periode": f"{deb}-{fin}", "rho": rho, "se": r1.bse["g1"],
                 "demi_vie_ans": hl, "demi_vie_basse": np.log(0.5) / np.log(lo) / per if 0 < lo < 1 else 0.0,
                 "demi_vie_haute": np.log(0.5) / np.log(hi) / per, "somme_AR2": r2.params["g1"] + r2.params["g2"], "n": int(r1.nobs)})
for nom, g in G.items():
    for deb, fin, dums in ((1985, 2019, ()), (1999, 2019, ()), (1985, 2025, (2020, 2021))):
        ar(g, nom, deb, fin, dums=dums)
for nom, g in (("NAWRU_interpole", uq - nq), ("HP_1600", uq - hpq)):
    ar(g, nom, pd.Period("1985Q1", "Q"), pd.Period("2019Q4", "Q"), freq="Q")
    ar(g, nom, pd.Period("1999Q1", "Q"), pd.Period("2019Q4", "Q"), freq="Q")
R = pd.DataFrame(rows); R.to_csv(OUT / "z201_vitesse.csv", index=False)
pd.set_option("display.width", 200); print(R.round(2).to_string(index=False))
