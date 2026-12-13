"""D8 — Résidu comptable des programmes avant / après routage des flux (pE6 → pE7), décomposition Mélenchon."""
import sys, pathlib, pickle
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
OUT = pathlib.Path(__file__).parent / "resultats"
progs = programmes()
rows, traj = [], {}
for conf in sys.argv[1:]:
    env = G.Environnement.charger(conf, "part_constante")
    reg = G.regime_central("R2", "centrale")
    r = G.simuler(env, reg); b = r["trajectoire"]; traj[(conf, "reference")] = b
    for pn in ("melenchon", "le_pen", "philippe"):
        a = G.simuler(env, reg, progs[pn], effort_impose=r["effort"], ref_traj=b)["trajectoire"]; traj[(conf, pn)] = a
        for t in (2027, 2030, 2036, 2046):
            pnm = a.pib_nominal[t]
            rows.append({"conf": conf, "variante": pn, "annee": t, "residu_ecart": residu_s12(a)[t] - residu_s12(b)[t],
                         "dette_pt": a.dette_pib[t] - b.dette_pib[t], "PIB_%": 100 * np.log(a.pib[t] / b.pib[t]),
                         "prix_%": 100 * np.log(a.pc[t] / b.pc[t]), "chomage_pt": a.chomage[t] - b.chomage[t],
                         "prelev_%PIB": 100 * a.prelevements_patrimoine[t] / pnm if "prelevements_patrimoine" in a else np.nan,
                         "fbcf_s11_ecart_%PIB": 100 * (a.fbcf_s11[t] / pnm - b.fbcf_s11[t] / b.pib_nominal[t]),
                         "dette_s11_ecart_%PIB": 100 * (a.dette_s11[t] / pnm - b.dette_s11[t] / b.pib_nominal[t]),
                         "cap_men_ecart": 100 * (a.capacite_menages[t] / pnm - b.capacite_menages[t] / b.pib_nominal[t]),
                         "cap_s11_ecart": 100 * (a.capacite_s11[t] / pnm - b.capacite_s11[t] / b.pib_nominal[t])})
    print(conf, "fait", flush=True)
D = pd.DataFrame(rows); D.to_csv(OUT / ("d8_residus_" + "_".join(sys.argv[1:]) + ".csv"), index=False)
pickle.dump(traj, open(OUT / ("d8_traj_" + "_".join(sys.argv[1:]) + ".pkl"), "wb"))
print(D.round(2).to_string())
