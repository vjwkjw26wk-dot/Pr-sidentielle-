"""L1-05 — Robustesse de la prime souveraine (L1-01) et persistance de l'écart OAT-Bund.

1. Panel : pays, années, observations.
2. Profil du seuil : 60 à 130 % du PIB (pas de 5), R², pente au-delà du seuil (erreurs groupées par pays).
3. Bootstrap par pays (B = 500, tirage avec remise des 9 pays) : intervalle du seuil retenu et de la pente au-delà
   de 90 %.
4. Effets fixes : aucun, pays, années, pays + années.
5. Endogénéité : dette retardée de 2 ans ; doubles moindres carrés (dette t−1 et son terme de seuil instrumentés par
   dette t−3 et son terme de seuil).
6. Exclusion d'un pays à la fois.
7. Persistance : AR(1) des résidus annuels du modèle central par pays (demi-vie de l'écart excédentaire), et AR(1)
   mensuel de l'écart français 1999-2026 autour de sa moyenne mobile sur 24 mois.
Sortie : resultats/l105_robustesse.json et l105.md. Statut : [E].
"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src")]
import numpy as np, pandas as pd, statsmodels.api as sm
import m24_monetaire as M24
from telechargement import telecharger, jsonstat_dict

OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
RNG = np.random.default_rng(20261210)


def panel():
    p = M24.panel_souverain().copy()
    base = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
    g = M24._eurostat(base + "gov_10dd_edpt1?format=JSON&lang=en&unit=PC_GDP&sector=S13&na_item=GD&na_item=B9&"
                      + "&".join(f"geo={c}" for c in ["DE"] + M24.PAYS_PANEL), "eurostat_gov_10dd_edpt1_panel_ZE.json")
    Gd = {(k[-3], k[-2], int(k[-1])): float(v) for k, v in g.items()}
    for L in (2, 3):
        p[f"dette_{L}"] = [Gd.get(("GD", c, t - L), np.nan) for c, t in zip(p.pays, p.annee)]
    return p.reset_index(drop=True)


def fit(p, seuil=90.0, fe=("pays", "annee"), dette="dette_1", groups=True):
    X = pd.DataFrame({"dette": p[dette], "sup": (p[dette] - seuil).clip(lower=0), "solde": p.solde_1})
    if fe:
        X = pd.concat([X, pd.get_dummies(p[list(fe)].astype(str), drop_first=True).astype(float)], axis=1)
    m = sm.OLS(p.ecart, sm.add_constant(X), missing="drop")
    return m.fit(cov_type="cluster", cov_kwds={"groups": p.pays}) if groups else m.fit()


def iv(p, seuil=90.0):
    q = p.dropna(subset=["dette_3"]).reset_index(drop=True)
    fe = pd.get_dummies(q[["pays", "annee"]].astype(str), drop_first=True).astype(float)
    Z = pd.concat([pd.DataFrame({"z1": q.dette_3, "z2": (q.dette_3 - seuil).clip(lower=0), "solde": q.solde_1}), fe], axis=1)
    Zc = sm.add_constant(Z)
    endo = pd.DataFrame({"dette": q.dette_1, "sup": (q.dette_1 - seuil).clip(lower=0)})
    fs = {c: sm.OLS(endo[c], Zc).fit() for c in endo}
    Xh = pd.concat([pd.DataFrame({c: fs[c].fittedvalues for c in endo}), pd.DataFrame({"solde": q.solde_1}), fe], axis=1)
    m2 = sm.OLS(q.ecart, sm.add_constant(Xh)).fit()
    # erreurs 2SLS : résidus calculés avec les régresseurs observés
    Xo = sm.add_constant(pd.concat([endo, pd.DataFrame({"solde": q.solde_1}), fe], axis=1))
    u = q.ecart - Xo.values @ m2.params.values
    XhA = sm.add_constant(Xh).values
    bread = np.linalg.inv(XhA.T @ XhA)
    meat = sum(np.outer(XhA[q.pays == g].T @ u[q.pays == g], XhA[q.pays == g].T @ u[q.pays == g]) for g in q.pays.unique())
    se = np.sqrt(np.diag(bread @ meat @ bread))
    k = list(sm.add_constant(Xh).columns)
    return {"n": int(len(q)), "F_premier_etage_sup": float(fs["sup"].fvalue),
            "coef": {c: float(m2.params[c]) for c in ("dette", "sup", "solde")},
            "se": {c: float(se[k.index(c)]) for c in ("dette", "sup", "solde")}}


def main():
    p = panel()
    out = {"panel": {"pays": sorted(p.pays.unique()), "annees": [int(p.annee.min()), int(p.annee.max())], "n": int(len(p)),
                     "obs_par_pays": p.groupby("pays").size().to_dict(),
                     "dette_au_dela_90_part_obs": float((p.dette_1 > 90).mean())}}
    prof = {}
    for s in range(60, 135, 5):
        m = fit(p, s)
        prof[s] = {"r2": float(m.rsquared), "pente_sup": float(m.params["sup"]), "se_sup": float(m.bse["sup"]),
                   "pente_lin": float(m.params["dette"]), "solde": float(m.params["solde"])}
    out["profil_seuil"] = prof
    out["seuil_meilleur_r2"] = int(max(prof, key=lambda s: prof[s]["r2"]))
    pays = p.pays.unique(); bs_seuil, bs_pente = [], []
    for _ in range(500):
        tir = RNG.choice(pays, len(pays), replace=True)
        q = pd.concat([p[p.pays == c].assign(pays=f"{c}_{i}") for i, c in enumerate(tir)], ignore_index=True)
        try:
            r2 = {s: fit(q, s, groups=False).rsquared for s in range(60, 135, 10)}
            bs_seuil.append(max(r2, key=r2.get))
            bs_pente.append(float(fit(q, 90, groups=False).params["sup"]))
        except Exception:
            continue
    out["bootstrap"] = {"B": len(bs_pente), "seuil_p10_p50_p90": [float(np.percentile(bs_seuil, x)) for x in (10, 50, 90)],
                        "pente_sup90_p5_p50_p95": [float(np.percentile(bs_pente, x)) for x in (5, 50, 95)]}
    out["effets_fixes"] = {str(fe): {k: float(fit(p, 90, fe).params[k]) for k in ("dette", "sup", "solde")}
                           for fe in ((), ("pays",), ("annee",), ("pays", "annee"))}
    m2 = fit(p.dropna(subset=["dette_2"]), 90, dette="dette_2")
    out["dette_retard_2"] = {k: float(m2.params[k]) for k in ("dette", "sup", "solde")} | {"se_sup": float(m2.bse["sup"])}
    out["iv_dette_t3"] = iv(p)
    out["sans_un_pays"] = {c: float(fit(p[p.pays != c], 90).params["sup"]) for c in pays}
    hors = p[~p.annee.between(2010, 2013)].reset_index(drop=True)
    mc = fit(hors, 90)
    res = (hors.ecart - mc.fittedvalues).rename("u")
    h = hors.assign(u=res.values).sort_values(["pays", "annee"])
    h["u_1"] = h.groupby("pays").u.shift(1)
    h["a_1"] = h.groupby("pays").annee.shift(1)
    h = h[(h.annee - h.a_1) == 1].dropna(subset=["u", "u_1"])
    a = sm.OLS(h.u, sm.add_constant(h.u_1)).fit(cov_type="cluster", cov_kwds={"groups": h.pays})
    rho = float(a.params["u_1"])
    out["persistance_residus_annuels"] = {"rho": rho, "se": float(a.bse["u_1"]),
                                          "demi_vie_ans": float(np.log(0.5) / np.log(rho)) if 0 < rho < 1 else None}
    u = ("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/irt_lt_mcby_m?format=JSON&lang=en&geo=DE&geo=FR&sinceTimePeriod=1999-01")
    s = jsonstat_dict(json.loads(telecharger(u, "eurostat_irt_lt_mcby_m_FR_DE_1999.json").read_text()))
    fr = pd.Series({k[-1]: float(v) for k, v in s.items() if k[-2] == "FR" and v is not None}).sort_index()
    de = pd.Series({k[-1]: float(v) for k, v in s.items() if k[-2] == "DE" and v is not None}).sort_index()
    sp = (fr - de).dropna()
    dev = (sp - sp.rolling(24, min_periods=12).mean().shift(1)).dropna()
    b = sm.OLS(dev.values[1:], sm.add_constant(dev.values[:-1])).fit(cov_type="HAC", cov_kwds={"maxlags": 6})
    rm = float(b.params[1])
    out["persistance_mensuelle_FR"] = {"rho_mensuel": rm, "se": float(b.bse[1]), "rho_annuel_equivalent": rm ** 12,
                                       "demi_vie_mois": float(np.log(0.5) / np.log(rm)) if 0 < rm < 1 else None, "n": int(len(dev))}
    (OUT / "l105_robustesse.json").write_text(json.dumps(out, indent=1, default=str))
    L = ["# L1-05 — Robustesse de la prime souveraine", "",
         f"Panel : {len(pays)} pays ({', '.join(sorted(pays))}), {out['panel']['annees'][0]}-{out['panel']['annees'][1]}, n = {out['panel']['n']} ; {100*out['panel']['dette_au_dela_90_part_obs']:.0f} % des observations au-delà de 90 % de dette.", "",
         "| Seuil | R² | Pente au-delà (pb/pt) | e.-t. | Pente en deçà | Solde |", "|---|---|---|---|---|---|"]
    for s_, v in prof.items():
        L.append(f"| {s_} | {v['r2']:.3f} | {100*v['pente_sup']:.1f} | {100*v['se_sup']:.1f} | {100*v['pente_lin']:.1f} | {100*v['solde']:.1f} |")
    bsd = out["bootstrap"]
    L += ["", f"Bootstrap par pays (B = {bsd['B']}) : seuil p10/p50/p90 = {bsd['seuil_p10_p50_p90']} ; pente au-delà de 90 % p5/p50/p95 = {[round(100*x,1) for x in bsd['pente_sup90_p5_p50_p95']]} pb/pt.",
          "", "Effets fixes (pente au-delà de 90 %, pb/pt) : " + "; ".join(f"{k} {100*v['sup']:.1f}" for k, v in out["effets_fixes"].items()),
          f"Dette retardée de 2 ans : {100*out['dette_retard_2']['sup']:.1f} pb/pt (e.-t. {100*out['dette_retard_2']['se_sup']:.1f}).",
          f"Doubles moindres carrés (instrument dette t−3) : {100*out['iv_dette_t3']['coef']['sup']:.1f} pb/pt (e.-t. {100*out['iv_dette_t3']['se']['sup']:.1f}), F de premier étage {out['iv_dette_t3']['F_premier_etage_sup']:.0f}.",
          "Sans un pays (pb/pt) : " + "; ".join(f"{k} {100*v:.1f}" for k, v in out["sans_un_pays"].items()),
          f"Persistance des résidus annuels : ρ = {rho:.2f} (e.-t. {out['persistance_residus_annuels']['se']:.2f}), demi-vie {out['persistance_residus_annuels']['demi_vie_ans']} ans.",
          f"Écart français mensuel autour de sa moyenne mobile : ρ mensuel {rm:.3f}, équivalent annuel {rm**12:.2f}, demi-vie {out['persistance_mensuelle_FR']['demi_vie_mois']} mois."]
    (OUT / "l105.md").write_text("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()
