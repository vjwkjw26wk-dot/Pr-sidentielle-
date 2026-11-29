"""V2-01 — ré-estimation des équations de commerce extérieur (données annuelles ouvertes du modèle, Insee comptes
nationaux ; demande adressée = importations de l'UE en volume, Eurostat ; prix concurrents = leur prix).
Spécifications :
  X-diff  : Δln X = a + β Δln DM + ε Δln(px/pw)                               (v1.2, forme retenue)
  X-ecm   : Δln X = a + β Δln DM + ε Δln(px/pw) + λ[ln X − ln DM − η ln(px/pw)]₋₁ (+ tendance)   (forme Mésange)
  X-ecm-c : idem, élasticité à la demande contrainte à 1 à long terme (ln(X/DM) en niveau)
  M-ecm   : forme v1.2 (demande pondérée, prix relatif pm/ppib, tendance de pénétration)
  M-ecm-c : idem sans tendance (la tendance absorbe l'effet prix)
  M-ecm-tuc : + Δ TUC industrie (exploratoire, court terme ; seulement si la série est disponible)
Fenêtres : 1997-2019 (référence), 1997-2008 et 2009-2019 (sous-périodes indépendantes), 1997-2024 (avec crise).
Test hors échantillon : estimation 1997-2012, prévision dynamique 2013-2019 (erreur de niveau en fin de période).
Sortie : resultats/v201_commerce_estimation.csv et .md"""
import pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd, statsmodels.api as sm
import m7_series as S, m7_equations as E

m = S.macro()
D = E.demande_ponderee(m)


def ols(y, X, ok):
    d = pd.concat([y.rename("y"), X], axis=1)[ok].dropna()
    return sm.OLS(d["y"], sm.add_constant(d.drop(columns="y"))).fit()


def jeu(nom):
    if nom.startswith("X"):
        ly, ld, lp = np.log(m.x), np.log(m.ue_m), np.log(m.p_x / m.p_ue_m)
    else:
        ly, ld, lp = np.log(m.m), np.log(D), np.log(m.p_m / m.p_pib)
    X = pd.DataFrame({"dld": ld.diff(), "dlp": lp.diff()})
    if nom in ("X-diff",):
        return ly.diff(), X
    if nom.endswith("-c"):
        X = X.assign(ecart_1=(ly - ld).shift(1), lp_1=lp.shift(1))
    else:
        X = X.assign(ly_1=ly.shift(1), ld_1=ld.shift(1), lp_1=lp.shift(1))
    if nom in ("M-ecm", "X-ecm-t"):
        X = X.assign(t=m.index - 2010)
    if nom == "M-ecm-tuc" and "tuc" in m:
        X = X.assign(dtuc=m.tuc.diff())
    return ly.diff(), X


def lire(nom, r):
    p, tv = r.params, r.tvalues
    out = dict(spec=nom, n=int(r.nobs), r2=r.rsquared, se=np.sqrt(r.scale), ct_demande=p.get("dld"), ct_prix=p.get("dlp"),
               t_ct_prix=tv.get("dlp"))
    if "ly_1" in p or "ecart_1" in p:
        lam = p.get("ly_1", p.get("ecart_1"))
        out.update(lam=lam, t_lam=tv.get("ly_1", tv.get("ecart_1")), lt_prix=-p["lp_1"] / lam,
                   lt_demande=(-p["ld_1"] / lam if "ld_1" in p else 1.0))
        # écart type de l'élasticité de long terme (méthode delta)
        cv = r.cov_params(); kl = "ly_1" if "ly_1" in p else "ecart_1"
        g = np.zeros(len(p)); ix = list(p.index)
        g[ix.index("lp_1")] = -1 / lam; g[ix.index(kl)] = p["lp_1"] / lam ** 2
        out["se_lt_prix"] = float(np.sqrt(g @ cv.values @ g))
    if "dtuc" in p:
        out.update(tuc=p["dtuc"], t_tuc=tv["dtuc"])
    if "t" in p and ("ly_1" in p):
        out["tendance_lt_pct"] = -100 * p["t"] / p["ly_1"]
    return out


rows = []
SPECS = ["X-diff", "X-ecm", "X-ecm-t", "X-ecm-c", "M-ecm", "M-ecm-c"] + (["M-ecm-tuc"] if "tuc" in m else [])
FEN = {"1997-2019": (1997, 2019), "1997-2008": (1997, 2008), "2009-2019": (2009, 2019), "1997-2024": (1997, 2024)}
for nom in SPECS:
    y, X = jeu(nom)
    for f, (a, b) in FEN.items():
        ok = (m.index >= a) & (m.index <= b)
        if nom == "1997-2024" and nom.startswith("X"):
            pass
        try:
            rows.append({"fenetre": f, **lire(nom, ols(y, X, ok))})
        except Exception as e:  # noqa: BLE001
            rows.append({"fenetre": f, "spec": nom, "erreur": str(e)})


def hors_echantillon(nom, a=1997, b=2012, h=(2013, 2019)):
    y, X = jeu(nom)
    r = ols(y, X, (m.index >= a) & (m.index <= b))
    ly = np.log(m.x if nom.startswith("X") else m.m)
    sim = {b: float(ly[b])}
    for t in range(h[0], h[1] + 1):
        x = X.loc[t].copy()
        if "ly_1" in x: x["ly_1"] = sim[t - 1]
        if "ecart_1" in x: x["ecart_1"] = sim[t - 1] - (np.log(m.ue_m if nom.startswith("X") else D))[t - 1]
        sim[t] = sim[t - 1] + float(r.params["const"] + sum(r.params[k] * x[k] for k in r.params.index if k != "const"))
    return 100 * (sim[h[1]] - float(ly[h[1]]))


hoe = {nom: hors_echantillon(nom) for nom in SPECS}
df = pd.DataFrame(rows)
df["hors_echantillon_2019_pct"] = df.spec.map(hoe).where(df.fenetre == "1997-2019")
out = R / "labo/fiches/V2/resultats/v201_commerce_estimation.csv"
df.to_csv(out, index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(df.round(3).to_string())
print("tuc disponible :", "tuc" in m, [c for c in m.columns if "tuc" in c.lower()])
