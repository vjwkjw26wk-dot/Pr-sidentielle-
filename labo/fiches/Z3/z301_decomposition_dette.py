"""Mandat Z3 (14 déc. 2026) — décomposition exhaustive et réconciliée de l'écart de ratio de dette en 2046 entre une
variante (a) et sa référence (b), en points de PIB.
Identité : Da/Ya − Db/Yb = (Da − Db)/Ya + Db·(1/Ya − 1/Yb) ; Da − Db = Σ_t [ΔE_prim + ΔI − ΔR] + Δ(stock-flux).
Niveau 1 (comptable) : chaque poste de recettes et de dépenses, intérêts, stock-flux, et effet du dénominateur sur le stock
hérité (dette fin 2026) et sur la dette nouvelle de la référence.
Niveau 2 (économique) : chaque flux est séparé en « mise à l'échelle neutre » (le flux de référence multiplié par
g_t = Ya_t/Yb_t − 1, croissance relative du PIB nominal) et en « écart réel ou relatif » (le reste). La somme des parts
neutres et de l'effet du dénominateur sur la dette nouvelle de référence est l'effet d'une inflation neutre sur les flux ;
l'effet du dénominateur sur le stock hérité est l'érosion du stock. Résidu exact nul (vérifié)."""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import numpy as np, pandas as pd
OUT = pathlib.Path(__file__).parent / "resultats"
T0, T1 = 2026, 2046
REC = {"impots_produits": "tva_etc", "impots_menages": "fp_impots_menages", "IS": "is_", "cotisations": "cotisations", "autres_recettes": "fp_autres_recettes"}
DEP = {"remunerations_publiques": "fp_remunerations_publiques", "conso_publique_hors_remun": "fp_conso_publique_hors_remun",
       "prestations_hors_ARE": None, "ARE": "fp_are", "autres_depenses": "fp_autres_depenses"}
def flux(x, k, t):
    if k == "prestations_hors_ARE":
        return x.prestations[t] - x.fp_are[t]
    return x[DEP.get(k) or REC.get(k)][t]
def decomposer(a, b, T=T1):
    Ya, Yb = a.pib_nominal[T], b.pib_nominal[T]
    out = {}
    ans = range(T0 + 1, T + 1)
    g = {t: a.pib_nominal[t] / b.pib_nominal[t] - 1 for t in ans}
    for k in REC:
        out[("recettes", k, "neutre")] = -sum(flux(b, k, t) * g[t] for t in ans) / Ya * 100
        out[("recettes", k, "reel_relatif")] = -sum(flux(a, k, t) - flux(b, k, t) * (1 + g[t]) for t in ans) / Ya * 100
    for k in DEP:
        out[("depenses", k, "neutre")] = sum(flux(b, k, t) * g[t] for t in ans) / Ya * 100
        out[("depenses", k, "reel_relatif")] = sum(flux(a, k, t) - flux(b, k, t) * (1 + g[t]) for t in ans) / Ya * 100
    def dep_prim(x, t):
        return x.depenses[t] - x.interets[t]
    def autres_dep(x, t):
        return dep_prim(x, t) - sum(flux(x, k, t) for k in DEP)
    def autres_rec(x, t):
        return x.recettes[t] - sum(flux(x, k, t) for k in REC)
    out[("depenses", "non_ventile", "total")] = sum(autres_dep(a, t) - autres_dep(b, t) for t in ans) / Ya * 100
    out[("recettes", "non_ventile", "total")] = -sum(autres_rec(a, t) - autres_rec(b, t) for t in ans) / Ya * 100
    out[("interets", "total", "neutre")] = sum(b.interets[t] * g[t] for t in ans) / Ya * 100
    out[("interets", "stock_supplementaire", "reel_relatif")] = sum(b.taux_apparent[t] / 100 * (a.dette[t - 1] - b.dette[t - 1] * (1 + g[t])) for t in ans) / Ya * 100
    out[("interets", "taux_apparent", "reel_relatif")] = sum(a.interets[t] - b.interets[t] * (1 + g[t]) - b.taux_apparent[t] / 100 * (a.dette[t - 1] - b.dette[t - 1] * (1 + g[t])) for t in ans) / Ya * 100
    sf = sum((a.dette[t] - a.dette[t - 1] + a.solde[t]) - (b.dette[t] - b.dette[t - 1] + b.solde[t]) for t in ans) / Ya * 100
    out[("stock_flux", "calage", "total")] = sf
    D0 = b.dette[T0]; assert abs(a.dette[T0] - D0) < 1e-6 * D0
    out[("denominateur", "stock_herite_2026", "neutre")] = 100 * D0 * (1 / Ya - 1 / Yb)
    out[("denominateur", "dette_nouvelle_reference", "neutre")] = 100 * (b.dette[T] - D0) * (1 / Ya - 1 / Yb)
    total = 100 * (a.dette[T] / Ya - b.dette[T] / Yb)
    s = sum(out.values()); out[("residu", "", "")] = total - s; out[("total", "", "")] = total
    return out, g
def resume(out):
    S = pd.Series(out)
    neutre_flux = S.xs("neutre", level=2).drop(("denominateur", "stock_herite_2026"), errors="ignore").sum()
    return {"effet_PIB_nominal_stock_herite": out[("denominateur", "stock_herite_2026", "neutre")],
            "effet_PIB_nominal_neutre_sur_flux_et_dette_nouvelle": neutre_flux,
            "recettes_reel_relatif": S.xs(("recettes",), level=[0]).xs("reel_relatif", level=1).sum() + out[("recettes", "non_ventile", "total")],
            "depenses_reel_relatif": S.xs(("depenses",), level=[0]).xs("reel_relatif", level=1).sum() + out[("depenses", "non_ventile", "total")],
            "interets_reel_relatif": out[("interets", "stock_supplementaire", "reel_relatif")] + out[("interets", "taux_apparent", "reel_relatif")],
            "stock_flux": out[("stock_flux", "calage", "total")], "residu": out[("residu", "", "")], "total": out[("total", "", "")]}
if __name__ == "__main__":
    rows, synth, gs = [], [], []
    for arch in ("B", "A"):
        T = pickle.load(open(RAC / f"labo/fiches/Z2/resultats/z203_traj_{arch}.pkl", "rb"))
        for nu in (0.0, 0.005):
            b = T[(nu, "reference")]
            for p in ("melenchon", "le_pen", "philippe"):
                a = T[(nu, p)]
                out, g = decomposer(a, b)
                for (n1, n2, n3), v in out.items():
                    rows.append({"arch": arch, "nu": nu, "prog": p, "bloc": n1, "poste": n2, "composante": n3, "pts_PIB": v})
                synth.append({"arch": arch, "nu": nu, "prog": p, **resume(out)})
                if p == "melenchon":
                    for t in (2030, 2036, 2041, 2046):
                        gs.append({"arch": arch, "nu": nu, "annee": t, "PIB_nominal_%": 100 * g[t], "prix_conso_%": 100 * (a.pc[t] / b.pc[t] - 1),
                                   "deflateur_PIB_%": 100 * (a.pib_nominal[t] / a.pib[t] / (b.pib_nominal[t] / b.pib[t]) - 1),
                                   "salaire_%": 100 * (a.salaire[t] / b.salaire[t] - 1), "taux_apparent_pt": a.taux_apparent[t] - b.taux_apparent[t],
                                   "OAT_pt": a.mon_oat[t] - b.mon_oat[t], "ecart_souverain_pt": a.mon_ecart_souverain[t] - b.mon_ecart_souverain[t],
                                   "taux_directeur_pt": a.mon_taux_directeur[t] - b.mon_taux_directeur[t], "dette_nominale_%": 100 * (a.dette[t] / b.dette[t] - 1)})
    R, Sy, Gg = pd.DataFrame(rows), pd.DataFrame(synth), pd.DataFrame(gs)
    R.to_csv(OUT / "z301_decomposition_detaillee.csv", index=False); Sy.to_csv(OUT / "z301_synthese.csv", index=False); Gg.to_csv(OUT / "z301_prix_taux.csv", index=False)
    pd.set_option("display.width", 250)
    print(Sy.round(2).to_string(index=False))
    m = R[(R.prog == "melenchon") & (R.arch == "B")].pivot_table(index=["bloc", "poste", "composante"], columns="nu", values="pts_PIB")
    print(m.round(2).to_string()); print(Gg.round(2).to_string(index=False))
