"""v1.2 : microsimulation (OpenFisca, M10) des trois barèmes hypothétiques de l'IR à 14 tranches (L05, LFI).
Sortie : phase9/resultats/bareme_<variante>.pkl (montants statiques, net de comportements, distribution)."""
import pathlib, pickle, sys, time, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / "src"), str(R), str(R / "rapport")]
import m23_regimes as G, m25_programmes as P, m27_corpus as C
from simulateur import executer as X
env_h = G.Environnement.charger("p4", "historique")
for v in (sys.argv[1:] or ["central", "modere", "fort"]):
    t0 = time.time()
    out = {}
    for niv in ("centrale", "basse", "haute"):
        X.AUDIT["niveau_m13"] = niv
        tr = P.traduire([("bareme_ir_complet", {"bareme": [list(x) for x in C.BAREMES_IR_14[v]], "variante": v}, 2028)],
                        env_h, f"L05_{v}", microsimulation="calcul")
        out[niv] = {k: tr.get(k) for k in ("mesure_menages", "comportements", "distribution", "inegalites", "groupes")}
    X.AUDIT["niveau_m13"] = "centrale"
    pickle.dump(out, open(R / "phase9" / "resultats" / f"bareme_{v}.pkl", "wb"))
    c = out["centrale"]["comportements"]["bareme_ir_complet"]
    print(v, f"{time.time() - t0:.0f} s", {k: round(x / 1e3, 2) for k, x in c.items()}, flush=True)
