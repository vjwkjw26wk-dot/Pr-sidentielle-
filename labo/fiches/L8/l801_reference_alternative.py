"""Dépendance des résultats à la référence : pG2 (productivité 0,7 %, prime souveraine estimée) contre une référence
alignée sur les conventions des projections publiques — productivité 1,0 % (scénario du COR) et/ou sans prime
endogène (taux BCE seuls). Aucune cible de dette. Régime R2 ; effort de la référence imposé aux programmes."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
progs = programmes()
rows = []
for conf in ("pG2", "pG2_p10"):
    env = G.Environnement.charger(conf, "part_constante")
    for prime in ("centrale", "aucune"):
        reg = G.regime_central("R2", prime)
        r = G.simuler(env, reg); b = r["trajectoire"]
        for t in (2030, 2036, 2046):
            g = 100 * ((b.pib_nominal[t] / b.pib_nominal[t - 5]) ** 0.2 - 1)
            rows.append({"conf": conf, "prime": prime, "variante": "reference", "annee": t, "dette": b.dette_pib[t],
                         "solde": b.solde_pib[t], "taux_apparent": b.taux_apparent[t], "g_nominale_5ans": g,
                         "chomage": b.chomage[t], "solde_ext": 100 * b.solde_exterieur[t] / b.pib_nominal[t],
                         "effort": float(b.impose_effort[t]) if "impose_effort" in b else np.nan})
        for pn in ("melenchon", "le_pen", "philippe"):
            a = G.simuler(env, reg, progs[pn], effort_impose=r["effort"], ref_traj=b)["trajectoire"]
            for t in (2030, 2036, 2046):
                rows.append({"conf": conf, "prime": prime, "variante": pn, "annee": t, **indicateurs(a, b, t),
                             "rdb_reel_%": 100 * np.log(a.rdb[t] / a.pc[t] / (b.rdb[t] / b.pc[t]))})
        pd.DataFrame(rows).to_csv(OUT / "l801_reference_alternative.csv", index=False)
        print(conf, prime, "fait", flush=True)
