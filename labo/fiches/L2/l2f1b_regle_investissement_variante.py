"""L2-F1 : la même économie sous R2 avec coupes d'investissement public (R2_inv), simulée en VARIANTE de la référence
R2 (pour que les écarts de stocks de capital, donc de productivité, soient calculés par M44)."""
import sys, pathlib, dataclasses
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
OUT = pathlib.Path(__file__).parent / "resultats"
rows = []
for conf in sys.argv[1:] or ["pF2", "pF1"]:
    env = G.Environnement.charger(conf, "part_constante")
    base = G.regime_central("R2", "centrale")
    parts = dict(base.budgetaire.parts)
    reg_inv = dataclasses.replace(base, budgetaire=dataclasses.replace(base.budgetaire, parts={**parts, "conso_publique": 0.0,
                                                                                            "investissement_public": parts.get("conso_publique", 0.0)}))
    r = G.simuler(env, base); b = r["trajectoire"]
    a = G.simuler(env, reg_inv, ref_traj=b)["trajectoire"]
    for t in (2030, 2036, 2046):
        d = {"conf": conf, "annee": t, "PIB_%": 100 * np.log(a.pib[t] / b.pib[t]), "chomage_pt": a.chomage[t] - b.chomage[t],
             "dette_pt": a.dette_pib[t] - b.dette_pib[t], "prix_%": 100 * np.log(a.pc[t] / b.pc[t])}
        if "stock_capital_public" in a:
            d.update({"KG_%": 100 * np.log(a.stock_capital_public[t] / b.stock_capital_public[t]),
                      "productivite_niveau_%": 100 * a.productivite_capital_niveau[t]})
        rows.append(d)
    print(conf, "fait", flush=True)
D = pd.DataFrame(rows); D.to_csv(OUT / "l2f1b_regle_investissement_variante.csv", index=False); print(D.round(2).to_string())
