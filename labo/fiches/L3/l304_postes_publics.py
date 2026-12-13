"""L2-G2 — Postes publics en effectifs (pG1) contre routage au prorata de G (pF5), R2 central, trois programmes."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
OUT = pathlib.Path(__file__).parent / "resultats"
progs = programmes()
rows = []
for conf in sys.argv[1:] or ["pF5", "pG1"]:
    env = G.Environnement.charger(conf, "part_constante")
    reg = G.regime_central("R2", "centrale")
    r = G.simuler(env, reg); b = r["trajectoire"]
    for pn in ("melenchon", "le_pen", "philippe"):
        a = G.simuler(env, reg, progs[pn], effort_impose=r["effort"], ref_traj=b)["trajectoire"]
        for t in (2028, 2030, 2032, 2036, 2046):
            pnm = a.pib_nominal[t]
            rows.append({"conf": conf, "variante": pn, "annee": t,
                         "emploi_nm_k": a.emploi_non_marchand[t] - b.emploi_non_marchand[t],
                         "emploi_k": a.emploi[t] - b.emploi[t],
                         "residu_ecart": residu_s12(a)[t] - residu_s12(b)[t],
                         "dette_pt": a.dette_pib[t] - b.dette_pib[t], "PIB_%": 100 * np.log(a.pib[t] / b.pib[t]),
                         "chomage_pt": a.chomage[t] - b.chomage[t]})
        pd.DataFrame(rows).to_csv(OUT / "l304_postes_publics.csv", index=False)
        print(conf, pn, "fait", flush=True)
print(pd.DataFrame(rows).round(2).to_string())
