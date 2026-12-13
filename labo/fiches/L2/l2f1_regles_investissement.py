"""L2-F1 : conséquences des restrictions d'investissement public imposées par une règle budgétaire.
R2 central (effort : consommation publique 30 %, prestations 20 %, ...) contre R2 dont 30 points de la part de la
consommation publique sont reportés sur l'investissement public ; avec capital endogène (pF2) et sans (pF1)."""
import sys, pathlib, dataclasses
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
OUT = pathlib.Path(__file__).parent / "resultats"
progs = programmes()
rows = []
for conf in sys.argv[1:] or ["pF2", "pF1"]:
    env = G.Environnement.charger(conf, "part_constante")
    base = G.regime_central("R2", "centrale")
    parts = dict(base.budgetaire.parts)
    cp = parts.get("conso_publique", 0.0)
    parts_inv = {**parts, "conso_publique": 0.0, "investissement_public": cp}
    reg_inv = dataclasses.replace(base, budgetaire=dataclasses.replace(base.budgetaire, parts=parts_inv))
    for nom, reg in (("R2", base), ("R2_inv", reg_inv)):
        r = G.simuler(env, reg); b = r["trajectoire"]
        for t in (2030, 2036, 2046):
            d = {"conf": conf, "regle": nom, "cas": "reference", "annee": t, "dette": b.dette_pib[t], "PIB_vol": b.pib[t],
                 "chomage": b.chomage[t], "effort": float(r["effort"].get(t, 0.0))}
            if "stock_capital_public" in b:
                d.update(kg=b.stock_capital_public[t], prod_niv=100 * b.productivite_capital_niveau[t])
            rows.append(d)
        for pn in ("melenchon", "le_pen", "philippe"):
            a = G.simuler(env, reg, progs[pn], effort_impose=r["effort"], ref_traj=b)["trajectoire"]
            for t in (2036, 2046):
                rows.append({"conf": conf, "regle": nom, "cas": pn, "annee": t, "dette": a.dette_pib[t] - b.dette_pib[t],
                             "PIB_vol": 100 * np.log(a.pib[t] / b.pib[t]), "chomage": a.chomage[t] - b.chomage[t]})
        print(conf, nom, "fait", flush=True)
D = pd.DataFrame(rows); D.to_csv(OUT / "l2f1_regles_investissement.csv", index=False)
print(D.round(2).to_string())
