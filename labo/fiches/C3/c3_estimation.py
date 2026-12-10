"""C3 — Ré-estimation des équations du commerce extérieur (données annuelles Insee, comptes nationaux base 2020 ;
demande mondiale : importations de l'UE (Eurostat) et demande mondiale adressée FMI (m7_series)).

Exportations : forme à correction d'erreur en niveau (parts de marché) :
    Δln X = a + β Δln DM + γ Δln RP + λ [ln(X/DM) − η ln RP − δ (t − 2010)]_{t−1}     (élasticité LT à DM = 1 imposée)
    RP = px / pw (prix relatif à l'export). Variante sans contrainte : ln DM_{t−1} libre.
Importations : Δln M = a + β Δln D + ε Δln(pm/p) + λ [ln M − κ ln D − η_m ln(pm/p) − τ (t − 2010)]_{t−1}
    κ libre (spécification du cœur, M7) ou κ = 1 (pénétration portée par la seule tendance τ).

Sorties : resultats/c3_estimation.json (coefficients retenus pour m40_commerce) et resultats/c3_estimation.md.
Usage : python3 labo/fiches/C3/c3_estimation.py
"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src")]
import numpy as np, pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.stattools import adfuller
import m7_series as S
import m7_equations as E

OUT = pathlib.Path(__file__).parent / "resultats"
OUT.mkdir(exist_ok=True)


def ols(y, X):
    X = sm.add_constant(X, has_constant="skip")
    ok = y.notna() & X.notna().all(axis=1)
    return sm.OLS(y[ok], X[ok]).fit(cov_type="HAC", cov_kwds={"maxlags": 1})


def adf(res):
    """ADF sur un résidu de long terme (sans constante) : statistique et p (MacKinnon, valeurs univariées : indicatif ;
    les valeurs critiques d'Engle-Granger à 2 régresseurs sont ≈ −3,8 à 5 %)."""
    r = adfuller(res.dropna(), maxlag=1, regression="n", autolag=None)
    return float(r[0]), float(r[1])


def donnees():
    m = S.macro()
    d = pd.DataFrame(index=m.index)
    d["lx"], d["lm"] = np.log(m.x), np.log(m.m)
    d["ldm_ue"] = np.log(m.ue_m)
    d["ldm_fmi"] = np.log(m.dm)
    d["lrp_ue"] = np.log(m.p_x / m.p_ue_m)            # prix relatif à l'export : px / prix des importations de l'UE
    d["lrp_pm"] = np.log(m.p_x / m.p_m)               # variante longue (1980-) : prix des importations françaises
    d["ld"] = np.log(E.demande_ponderee(m))
    d["lpm"] = np.log(m.p_m / m.p_pib)
    d["t"] = d.index - 2010
    return m, d


def export_ecm(d, dm, rp, debut, fin, tendance=True, libre=False, muettes=()):
    y = d.lx.diff()
    X = pd.DataFrame({"dldm": d[dm].diff(), "dlrp": d[rp].diff(), "ls_1": (d.lx - d[dm]).shift(1), "lrp_1": d[rp].shift(1)})
    if tendance:
        X["t_1"] = d.t - 1
    if libre:
        X["ldm_1"] = d[dm].shift(1)
    for a in muettes:
        X[f"d{a}"] = (d.index == a).astype(float)
    ok = (d.index >= debut) & (d.index <= fin)
    r = ols(y[ok], X[ok])
    lam = r.params["ls_1"]
    out = {"n": int(r.nobs), "R2": r.rsquared, "lambda": lam, "t_lambda": r.tvalues["ls_1"],
           "beta_cd": r.params["dldm"], "gamma_cd": r.params["dlrp"], "t_gamma_cd": r.tvalues["dlrp"],
           "eta_lt": -r.params["lrp_1"] / lam, "const": r.params["const"],
           "se_eta_lt": float(np.sqrt(_var_ratio(r, "lrp_1", "ls_1")))}
    if tendance:
        out["delta_lt_%"] = -100 * r.params["t_1"] / lam
    if libre:
        out["elast_dm_lt"] = 1 - r.params["ldm_1"] / lam
    # résidu de long terme (stationnarité)
    lr = d.lx - d[dm] - out["eta_lt"] * d[rp] - (out.get("delta_lt_%", 0) / 100) * d.t
    out["adf"], out["adf_p"] = adf(lr[ok])
    out["sigma"] = float(np.sqrt(r.scale))
    return r, out


def _var_ratio(r, a, b):
    """Variance de −a/b par la méthode delta."""
    pa, pb = r.params[a], r.params[b]
    V = r.cov_params().loc[[a, b], [a, b]].values
    g = np.array([-1 / pb, pa / pb ** 2])
    return float(g @ V @ g)


def export_ecm_impose(d, dm, rp, eta, debut, fin, tendance=True, muettes=()):
    """η de long terme imposé [L] : seuls λ, δ (tendance des parts de marché) et la dynamique sont estimés."""
    y = d.lx.diff()
    X = pd.DataFrame({"dldm": d[dm].diff(), "dlrp": d[rp].diff(), "e_1": (d.lx - d[dm] - eta * d[rp]).shift(1)})
    if tendance:
        X["t_1"] = d.t - 1
    for a in muettes:
        X[f"d{a}"] = (d.index == a).astype(float)
    ok = (d.index >= debut) & (d.index <= fin)
    r = ols(y[ok], X[ok])
    lam = r.params["e_1"]
    out = {"n": int(r.nobs), "R2": r.rsquared, "lambda": lam, "t_lambda": r.tvalues["e_1"], "beta_cd": r.params["dldm"],
           "gamma_cd": r.params["dlrp"], "t_gamma_cd": r.tvalues["dlrp"], "eta_lt": eta, "const": r.params["const"],
           "coef_t": r.params.get("t_1", 0.0), "sigma": float(np.sqrt(r.scale))}
    out["delta_lt_%"] = (-100 * r.params["t_1"] / lam) if tendance else 0.0
    lr = d.lx - d[dm] - eta * d[rp] - out["delta_lt_%"] / 100 * d.t
    out["adf"], out["adf_p"] = adf(lr[ok])
    return r, out


def export_ecm_conditionnel(d, eta, lam, debut=1997, fin=2019, dm="ldm_ue", rp="lrp_ue"):
    """λ et η imposés : constante, élasticités de court terme et tendance des parts de marché estimées par MCO sur
    Δln X − λ e_{t−1} (e = ln X − ln DM − η ln RP)."""
    e = (d.lx - d[dm] - eta * d[rp]).shift(1)
    y = d.lx.diff() - lam * e
    X = pd.DataFrame({"dldm": d[dm].diff(), "dlrp": d[rp].diff(), "t": d.t})
    ok = (d.index >= debut) & (d.index <= fin)
    r = ols(y[ok], X[ok])
    return r, {"n": int(r.nobs), "lambda": lam, "eta_lt": eta, "const": r.params["const"], "beta_cd": r.params["dldm"],
               "se_beta": r.bse["dldm"], "gamma_cd": r.params["dlrp"], "se_gamma": r.bse["dlrp"], "coef_t": r.params["t"],
               "se_coef_t": r.bse["t"], "delta_lt_%": -100 * r.params["t"] / lam, "R2": r.rsquared, "sigma": float(np.sqrt(r.scale))}


def import_ecm_impose(d, eta, debut, fin, muettes=()):
    """κ = 1 et η imposé [L] : λ, τ et la dynamique estimés."""
    y = d.lm.diff()
    X = pd.DataFrame({"dld": d.ld.diff(), "dlprel": d.lpm.diff(), "e_1": (d.lm - d.ld - eta * d.lpm).shift(1), "t": d.t})
    for a in muettes:
        X[f"d{a}"] = (d.index == a).astype(float)
    ok = (d.index >= debut) & (d.index <= fin)
    r = ols(y[ok], X[ok])
    lam = r.params["e_1"]
    out = {"n": int(r.nobs), "R2": r.rsquared, "lambda": lam, "t_lambda": r.tvalues["e_1"], "beta_cd": r.params["dld"],
           "eps_cd": r.params["dlprel"], "eta_lt": eta, "kappa_lt": 1.0, "const": r.params["const"], "coef_t": r.params["t"],
           "tau_lt_%": -100 * r.params["t"] / lam, "sigma": float(np.sqrt(r.scale))}
    lr = d.lm - d.ld - eta * d.lpm - out["tau_lt_%"] / 100 * d.t
    out["adf"], out["adf_p"] = adf(lr[ok])
    return r, out


def import_ecm(d, debut, fin, kappa_libre=True, tendance=True, muettes=()):
    y = d.lm.diff()
    X = pd.DataFrame({"dld": d.ld.diff(), "dlprel": d.lpm.diff()})
    if kappa_libre:
        X["lm_1"], X["ld_1"] = d.lm.shift(1), d.ld.shift(1)
        cle = "lm_1"
    else:
        X["lmd_1"] = (d.lm - d.ld).shift(1)
        cle = "lmd_1"
    X["lprel_1"] = d.lpm.shift(1)
    if tendance:
        X["t"] = d.t
    for a in muettes:
        X[f"d{a}"] = (d.index == a).astype(float)
    ok = (d.index >= debut) & (d.index <= fin)
    r = ols(y[ok], X[ok])
    lam = r.params[cle]
    out = {"n": int(r.nobs), "R2": r.rsquared, "lambda": lam, "t_lambda": r.tvalues[cle], "beta_cd": r.params["dld"],
           "eps_cd": r.params["dlprel"], "eta_lt": -r.params["lprel_1"] / lam, "se_eta_lt": float(np.sqrt(_var_ratio(r, "lprel_1", cle))),
           "kappa_lt": (-r.params["ld_1"] / lam) if kappa_libre else 1.0, "const": r.params["const"], "sigma": float(np.sqrt(r.scale))}
    out["tau_lt_%"] = (-100 * r.params["t"] / lam) if tendance else 0.0
    lr = d.lm - out["kappa_lt"] * d.ld - out["eta_lt"] * d.lpm - out["tau_lt_%"] / 100 * d.t
    out["adf"], out["adf_p"] = adf(lr[ok])
    return r, out


def main():
    m, d = donnees()
    L = ["# C3 — Estimations du commerce extérieur (données annuelles, comptes nationaux Insee base 2020)", ""]
    res = {}
    # ---------------------------------------------------------------- exportations
    specs = {
        "X1_ue_1996_2019_tend": dict(dm="ldm_ue", rp="lrp_ue", debut=1997, fin=2019, tendance=True),
        "X2_ue_1996_2019_sans_tend": dict(dm="ldm_ue", rp="lrp_ue", debut=1997, fin=2019, tendance=False),
        "X3_fmi_1996_2019_tend": dict(dm="ldm_fmi", rp="lrp_ue", debut=1997, fin=2019, tendance=True),
        "X4_fmi_pm_1983_2019_tend": dict(dm="ldm_fmi", rp="lrp_pm", debut=1984, fin=2019, tendance=True),
        "X5_ue_1996_2019_libre": dict(dm="ldm_ue", rp="lrp_ue", debut=1997, fin=2019, tendance=True, libre=True),
        "X6_ue_1996_2024_tend_muettes": dict(dm="ldm_ue", rp="lrp_ue", debut=1997, fin=2024, tendance=True, muettes=(2020, 2021)),
        "X7_ue_2000_2019_tend": dict(dm="ldm_ue", rp="lrp_ue", debut=2000, fin=2019, tendance=True),
    }
    rows = []
    for k, s in specs.items():
        r, o = export_ecm(d, **s)
        res[k] = o
        rows.append({"spécification": k, **{c: o.get(c) for c in ("n", "lambda", "t_lambda", "beta_cd", "gamma_cd", "eta_lt", "se_eta_lt",
                                                                  "delta_lt_%", "elast_dm_lt", "adf", "R2", "sigma")}})
    L += ["## Exportations (ECM, élasticité de long terme à la demande = 1 sauf X5)", "",
          pd.DataFrame(rows).set_index("spécification").round(3).to_markdown(), ""]
    # ---------------------------------------------------------------- importations
    specs_m = {
        "M0_coeur_1997_2019": dict(debut=1997, fin=2019, kappa_libre=True, tendance=True),
        "M1_kappa1_1997_2019": dict(debut=1997, fin=2019, kappa_libre=False, tendance=True),
        "M2_kappa1_1983_2019": dict(debut=1983, fin=2019, kappa_libre=False, tendance=True),
        "M3_libre_1983_2019": dict(debut=1983, fin=2019, kappa_libre=True, tendance=True),
        "M4_kappa1_2000_2019": dict(debut=2000, fin=2019, kappa_libre=False, tendance=True),
        "M5_kappa1_1983_2024_muettes": dict(debut=1983, fin=2024, kappa_libre=False, tendance=True, muettes=(2020, 2021)),
        "M6_kappa1_2008_2019": dict(debut=2008, fin=2019, kappa_libre=False, tendance=True),
    }
    rows = []
    for k, s in specs_m.items():
        r, o = import_ecm(d, **s)
        res[k] = o
        rows.append({"spécification": k, **{c: o.get(c) for c in ("n", "lambda", "t_lambda", "beta_cd", "eps_cd", "eta_lt", "se_eta_lt",
                                                                  "kappa_lt", "tau_lt_%", "adf", "R2", "sigma")}})
    rows = []
    for eta in (-0.4, -0.6, -0.73, -1.0):
        for nom, s in {"ue_1997_2019": dict(dm="ldm_ue", rp="lrp_ue", debut=1997, fin=2019),
                       "fmi_pm_1984_2019": dict(dm="ldm_fmi", rp="lrp_pm", debut=1984, fin=2019),
                       "ue_1997_2024_m": dict(dm="ldm_ue", rp="lrp_ue", debut=1997, fin=2024, muettes=(2020, 2021))}.items():
            r, o = export_ecm_impose(d, eta=eta, **s)
            k = f"XI_{nom}_eta{eta}"
            res[k] = o
            rows.append({"spécification": k, **{c: o.get(c) for c in ("n", "lambda", "t_lambda", "beta_cd", "gamma_cd", "t_gamma_cd",
                                                                      "delta_lt_%", "const", "coef_t", "adf", "R2", "sigma")}})
    L += ["## Exportations, η de long terme imposé (λ, tendance et dynamique estimés)", "",
          pd.DataFrame(rows).set_index("spécification").round(4).to_markdown(), ""]
    rows = []
    for eta in (-0.16, -0.27, -0.35, -0.6):
        for nom, s in {"1983_2019": dict(debut=1983, fin=2019), "1997_2019": dict(debut=1997, fin=2019),
                       "1983_2024_m": dict(debut=1983, fin=2024, muettes=(2020, 2021))}.items():
            r, o = import_ecm_impose(d, eta=eta, **s)
            k = f"MI_{nom}_eta{eta}"
            res[k] = o
            rows.append({"spécification": k, **{c: o.get(c) for c in ("n", "lambda", "t_lambda", "beta_cd", "eps_cd", "tau_lt_%",
                                                                      "const", "coef_t", "adf", "R2", "sigma")}})
    L += ["## Importations, κ = 1 et η imposé (λ, τ et dynamique estimés)", "",
          pd.DataFrame(rows).set_index("spécification").round(4).to_markdown(), ""]
    rows = []
    for eta in (-0.56, -0.73, -1.27):
        for lam in (-0.15, -0.25, -0.48):
            r, o = export_ecm_conditionnel(d, eta, lam)
            k = f"XC_eta{eta}_lam{lam}"
            res[k] = o
            rows.append({"spécification": k, **{c: o[c] for c in ("n", "const", "beta_cd", "se_beta", "gamma_cd", "se_gamma", "coef_t",
                                                                  "se_coef_t", "delta_lt_%", "R2", "sigma")}})
    L += ["## Exportations, λ et η imposés (1997-2019, demande UE) : dynamique et tendance conditionnelles", "",
          pd.DataFrame(rows).set_index("spécification").round(4).to_markdown(), ""]
    L += ["## Importations (ECM ; κ = élasticité de long terme à la demande pondérée, τ = tendance de pénétration %/an)", "",
          pd.DataFrame(rows).set_index("spécification").round(3).to_markdown(), ""]
    # pénétration observée M/D (volume) par sous-période
    pen = (d.lm - d.ld)
    L += ["## Pénétration observée : croissance annuelle moyenne de M/D (volume, %)", ""]
    for a, b in ((1983, 1990), (1990, 2000), (2000, 2008), (2008, 2019), (2019, 2024), (2000, 2019)):
        L.append(f"- {a}-{b} : {100 * (pen[b] - pen[a]) / (b - a):.2f} %/an ; M/PIB (volume) {m.m[a] / m.pib[a]:.3f} → {m.m[b] / m.pib[b]:.3f}")
    L.append("")
    (OUT / "c3_estimation.json").write_text(json.dumps(res, indent=1, default=float))
    (OUT / "c3_estimation.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
