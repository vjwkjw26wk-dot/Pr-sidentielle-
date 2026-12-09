"""V8-08 — Borne de Fisher (audit V7-D04) : l'OAT du monde du programme augmente de l'écart d'inflation annuelle
(prix à la consommation) entre le programme et la référence, calculé sur la simulation centrale. Les taux nominaux
compensent alors l'inflation propre à la France : l'érosion de la dette par les prix disparaît en partie.
Hypothèse extrême (la politique monétaire est européenne) : borne, pas variante centrale.
Sortie : labo/fiches/V8/resultats/v808_fisher.csv"""
import pathlib, pickle, sys
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R / "tests"), str(R / "labo/fiches/V8"), str(R / "labo/fiches/V3")]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P
from v802_sensibilites import indic

OUT = R / "labo/fiches/V8/resultats"
env = G.Environnement.charger("p5", "part_constante")
reg = G.regime("R2")
ref = G.simuler(env, reg)
b = ref["trajectoire"]
trads = pickle.load(open(OUT / "traductions_p5.pkl", "rb"))
rows = []
for c in ("melenchon", "le_pen", "philippe"):
    tr = trads[c][0]
    a0 = G.evaluer(env, reg, P.programme(tr), ref=ref)["variante"]["trajectoire"]
    dpi = 100 * (np.log(a0.pc / a0.pc.shift(1)) - np.log(b.pc / b.pc.shift(1))).fillna(0.0)

    def fisher(mod, ex, dpi=dpi):
        tl = ex.taux_long.copy().astype(float)
        for t in tl.index:
            if t >= 2027 and t in dpi.index:
                tl[t] = tl[t] + float(dpi[t])
        ex.taux_long = tl
    # variante appliquée au seul monde du programme (la référence reste celle du central) : les taux de M23 viennent de
    # l'environnement, non des écarts du programme
    a = G.simuler(env, reg, P.programme(tr), effort_impose=ref["effort"], ref_traj=b, variante_env=fisher)["trajectoire"]
    for t in (2031, 2036, 2046):
        rows.append({"programme": c, "annee": t, "variante": "central", **indic(a0, b, t)})
        rows.append({"programme": c, "annee": t, "variante": "Fisher", **indic(a, b, t)})
    print(c, "dette 2036 central %.2f Fisher %.2f" % (a0.dette_pib[2036] - b.dette_pib[2036], a.dette_pib[2036] - b.dette_pib[2036]), flush=True)
pd.DataFrame(rows).to_csv(OUT / "v808_fisher.csv", index=False)
