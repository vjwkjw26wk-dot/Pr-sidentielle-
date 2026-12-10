"""C4 — estimations sur données ouvertes (11 déc. 2026) :
  A. patrimoine des ménages (comptes de patrimoine Insee transmis à Eurostat) : niveaux 2025, composition ;
  B. consommation : MCE de M7 augmentée du patrimoine (financier, immobilier) et du taux réel en niveau ;
  C. valorisation du patrimoine immobilier (rapport au revenu) et taux réel ;
  D. transmission des taux de marché (Euribor 3 mois, OAT 10 ans) aux taux des crédits nouveaux (MIR, BCE), mensuel
     2003-2025, forme à correction d'erreur ; réponse annuelle moyenne à un choc permanent ; comparaison à M24.
Sorties : resultats/c4_estimation.json et .md. Données : c4_donnees.py (registre data/raw/registre).
"""
import io, json, pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd, statsmodels.api as sm
from telechargement import jsonstat_dict

RAW = R / "data" / "raw"
OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)


def _js(nom):
    return jsonstat_dict(json.loads((RAW / nom).read_text()))


def patrimoine() -> pd.DataFrame:
    fin, nfa, nf = _js("eurostat_nasa_10_f_bs_S14S15_FR.json"), _js("eurostat_nama_10_nfa_bs_S14S15_FR.json"), \
        _js("eurostat_nasa_10_nf_tr_S14S15_FR.json")
    an = range(1975, 2026)
    g = lambda d, *k: pd.Series({t: d.get((*k, str(t)), np.nan) for t in an}, dtype=float)  # noqa: E731
    df = pd.DataFrame({
        "actifs_fin": g(fin, "ASS", "F"), "passifs": g(fin, "LIAB", "F"), "depots": g(fin, "ASS", "F2"),
        "titres_dette": g(fin, "ASS", "F3"), "actions_fonds": g(fin, "ASS", "F5"), "assurance": g(fin, "ASS", "F6"),
        "logements": g(nfa, "N111N"), "terrains": g(nfa, "N211N"), "non_fin": g(nfa, "N1N") + g(nfa, "N2N"),
        "rdb": g(nf, "PAID", "B6G").fillna(g(nf, "RECV", "B6G")), "conso": g(nf, "PAID", "P3").fillna(g(nf, "RECV", "P3")),
        "d41_recus": g(nf, "RECV", "D41"), "d41_verses": g(nf, "PAID", "D41")})
    df["fin_net"] = df.actifs_fin - df.passifs
    df["immo"] = df.logements + df.terrains
    df["net"] = df.fin_net + df.non_fin
    return df


def _ols(y, X, hac=1):
    return sm.OLS(y, sm.add_constant(X), missing="drop").fit(cov_type="HAC", cov_kwds={"maxlags": hac})


def consommation(p: pd.DataFrame) -> dict:
    """MCE annuelle Δln C = a + b Δln RDBr + λ (ln C − ln RDBr)₋₁ + μ_k (W_k / C_nom)₋₁ + ν r_réel₋₁ (forme MPC :
    μ_k / (−λ) = propension marginale de long terme à consommer le patrimoine k, par euro) — C, RDB : comptes S14_S15
    (Eurostat) ; prix de la consommation : déflateur de M7 (comptes nationaux) ; taux réel : OAT − inflation (pc)."""
    import m7_series as S
    m = S.charger() if hasattr(S, "charger") else None
    if m is None:
        import m8_modele as M8
        m = M8.Modele(2022).macro
    pc = (m.c_cp / m.c).reindex(p.index)
    d = pd.DataFrame({"lc": np.log(p.conso / pc), "ly": np.log(p.rdb / pc), "wf": p.fin_net / p.conso, "wi": p.immo / p.conso,
                      "w": p.net / p.conso, "r": m.taux_long.reindex(p.index) - 100 * np.log(pc).diff()})
    res = {}
    specs = {"total_1996_2019": (["w"], 1996, 2019), "fin_immo_1996_2019": (["wf", "wi"], 1996, 2019),
             "immo_1980_2019": (["wi"], 1980, 2019), "taux_reel_1980_2019": (["r"], 1980, 2019),
             "immo_taux_1980_2019": (["wi", "r"], 1980, 2019)}
    for nom, (vars_, a, b) in specs.items():
        X = pd.DataFrame({"dly": d.ly.diff(), "ecart_1": (d.lc - d.ly).shift(), **{v + "_1": d[v].shift() for v in vars_}})
        y = d.lc.diff()
        s = (X.index >= a) & (X.index <= b)
        r = _ols(y[s], X[s])
        lam = r.params["ecart_1"]
        res[nom] = {"n": int(r.nobs), "lambda": float(lam), "t_lambda": float(r.tvalues["ecart_1"]),
                    **{f"{v}": float(r.params[v + "_1"]) for v in vars_}, **{f"t_{v}": float(r.tvalues[v + "_1"]) for v in vars_},
                    **{f"lt_{v}": float(-r.params[v + "_1"] / lam) for v in vars_}}
    return res


def immobilier(p: pd.DataFrame) -> dict:
    """Δln(W_immo/RDB) = a + γ ln(W_immo/RDB)₋₁ + δ r_réel₋₁ + β Δr_réel (1980-2019) : semi-élasticité de long terme −δ/γ."""
    import m8_modele as M8
    m = M8.Modele(2022).macro
    pc = (m.c_cp / m.c).reindex(p.index)
    r = m.taux_long.reindex(p.index) - 100 * np.log(pc).diff()
    lw = np.log(p.immo / p.rdb)
    X = pd.DataFrame({"lw_1": lw.shift(), "r_1": r.shift(), "dr": r.diff()})
    out = {}
    for a, b in ((1980, 2019), (1996, 2019)):
        s = (X.index >= a) & (X.index <= b)
        z = _ols(lw.diff()[s], X[s])
        out[f"{a}_{b}"] = {"n": int(z.nobs), "gamma": float(z.params["lw_1"]), "delta": float(z.params["r_1"]),
                           "t_delta": float(z.tvalues["r_1"]), "semi_elast_lt": float(-z.params["r_1"] / z.params["lw_1"]),
                           "impact_dr": float(z.params["dr"]), "t_dr": float(z.tvalues["dr"])}
    return out


def _mensuel(nom):
    d = pd.read_csv(io.StringIO((RAW / nom).read_text()))
    return pd.Series(d.OBS_VALUE.values, index=pd.PeriodIndex(d.TIME_PERIOD, freq="M")).astype(float)


def transmission() -> dict:
    """Δr_t = a + b_i Δi_t + b_o Δoat_t + γ r_{t−1} + δ_i i_{t−1} + δ_o oat_{t−1} (mensuel, 2003-01 à 2025-12, HAC 12).
    Long terme : θ = −δ/γ. Variante contrainte (homogénéité θ_i + θ_o = 1) : r − oat sur (i − oat). Réponse annuelle
    moyenne (années 1 à 5) à un choc permanent de +1 pt de chacun des deux taux, simulée sur le modèle mensuel."""
    i = _mensuel("ecb_fm_euribor3m_mensuel.csv"); o = _mensuel("ecb_irs_fr_oat10_mensuel.csv")
    out = {}
    for nom, f in (("entreprises", "ecb_mir_fr_snf_composite.csv"), ("menages", "ecb_mir_fr_menages_habitat.csv"),
                   ("menages_conso", "ecb_mir_fr_menages_conso.csv")):
        r = _mensuel(f)
        d = pd.DataFrame({"r": r, "i": i, "o": o}).dropna()
        d = d[(d.index >= pd.Period("2003-01", "M")) & (d.index <= pd.Period("2025-12", "M"))]
        X = pd.DataFrame({"di": d.i.diff(), "do": d.o.diff(), "r_1": d.r.shift(), "i_1": d.i.shift(), "o_1": d.o.shift()})
        z = _ols(d.r.diff(), X, hac=12)
        g = z.params["r_1"]
        th_i, th_o = -z.params["i_1"] / g, -z.params["o_1"] / g
        # test de l'homogénéité : r − oat = f(i − oat) ⇔ δ_i + δ_o + γ = 0
        wt = z.t_test("r_1 + i_1 + o_1 = 0")
        # réponse mensuelle à un choc permanent (+1 pt) de i ou d'oat, moyennée par année
        rep = {}
        for k, (bi, bo) in (("i", (1, 0)), ("oat", (0, 1))):
            rr, path = 0.0, []
            for mth in range(60):
                dxi, dxo = (bi, bo) if mth == 0 else (0, 0)
                rr = rr + z.params["di"] * dxi + z.params["do"] * dxo + g * rr + z.params["i_1"] * bi + z.params["o_1"] * bo
                path.append(rr)
            rep[k] = [float(np.mean(path[12 * a:12 * a + 12])) for a in range(5)]
        out[nom] = {"n": int(z.nobs), "periode": f"{d.index[0]}-{d.index[-1]}", "gamma_mensuel": float(g),
                    "t_gamma": float(z.tvalues["r_1"]), "theta_i": float(th_i), "theta_oat": float(th_o),
                    "impact_di": float(z.params["di"]), "impact_doat": float(z.params["do"]),
                    "p_homogeneite": float(wt.pvalue), "somme_lt": float(th_i + th_o),
                    "reponse_annuelle_i": rep["i"], "reponse_annuelle_oat": rep["oat"], "r2": float(z.rsquared)}
    try:
        import m24_monetaire as M24
        p = M24.parametres()
        out["m24"] = {k: float(v) for k, v in p.items() if k.startswith(("menages", "entreprises"))}
    except Exception as e:  # noqa: BLE001
        out["m24"] = {"erreur": str(e)}
    return out


def main():
    p = patrimoine()
    out = {"patrimoine_2025": {k: float(p.loc[2025, k]) for k in ("actifs_fin", "passifs", "fin_net", "depots", "actions_fonds",
                                                                    "assurance", "titres_dette", "immo", "non_fin", "net", "rdb", "conso")},
           "ratios": {str(t): {"net/rdb": float(p.net[t] / p.rdb[t]), "fin_net/rdb": float(p.fin_net[t] / p.rdb[t]),
                               "immo/rdb": float(p.immo[t] / p.rdb[t])} for t in (1980, 1995, 2005, 2015, 2019, 2022, 2025)}}
    out["consommation"] = consommation(p)
    out["immobilier"] = immobilier(p)
    out["transmission"] = transmission()
    (OUT / "c4_estimation.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
