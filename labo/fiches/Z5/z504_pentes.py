"""Mandat Z5 — pentes « points de dette (et autres indicateurs) par point de u* » à partir des bornes simulées (z502 :
basse, médiane), de la borne haute (= valeurs actuelles, z401 F0/F3/F6) et du point sans déplacement de u* (z402, F0
seulement). Par programme, horizon (2036, 2046) et fermeture."""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/Z5")]
import numpy as np, pandas as pd
from z5_commun import indicateurs
OUT = pathlib.Path(__file__).parent / "resultats"; Z4 = RAC / "labo/fiches/Z4/resultats"
T401 = {}
for f in Z4.glob("z401_traj_*.pkl"):
    T401.update(pickle.load(open(f, "rb")))
T402 = pickle.load(open(Z4 / "z402_traj.pkl", "rb"))
MAP = {"F0": "F0_Z_historique", "F3": "F3_Z_rho010", "F6": "F6_sans_Z"}
pts = []
for conf, nom in MAP.items():
    T = pickle.load(open(OUT / f"z502_traj_{conf}.pkl", "rb")); b = T["reference"]
    assert abs(b.dette_pib[2046] - T401[(nom, "reference")].dette_pib[2046]) < 1e-6
    for p in ("melenchon", "le_pen", "philippe"):
        cas = {"basse": T[(p, "basse")], "mediane": T[(p, "mediane")], "actuel": T401[(nom, p)]}
        if conf == "F0":
            cas["zero"] = T402[(p, "d_sans_ustar")]
        for k, a in cas.items():
            for t in (2036, 2046):
                pts.append({"fermeture": conf, "prog": p, "cas": k, "annee": t, **indicateurs(a, b, t)})
D = pd.DataFrame(pts); D.to_csv(OUT / "z504_points.csv", index=False)
pente = []
for (conf, p, t), g in D.groupby(["fermeture", "prog", "annee"]):
    g = g.set_index("cas")
    for a1, a2 in (("zero", "basse"), ("basse", "mediane"), ("mediane", "actuel"), ("basse", "actuel")):
        if a1 in g.index and a2 in g.index and abs(g.du_star[a2] - g.du_star[a1]) > 0.05:
            du = g.du_star[a2] - g.du_star[a1]
            pente.append({"fermeture": conf, "prog": p, "annee": t, "segment": f"{a1}->{a2}", "du_star": du,
                          **{f"{k}_par_pt": (g[k][a2] - g[k][a1]) / du for k in ("dette_pt", "PIB_reel_%", "PIB_nominal_%", "chomage_pt", "emploi_k", "prix_%", "Zdev_%PIB", "epargne_pt")}})
Pn = pd.DataFrame(pente); Pn.to_csv(OUT / "z504_pentes.csv", index=False)
pd.set_option("display.width", 250); print(Pn.round(2).to_string(index=False))
print(D[D.annee == 2046].round(2).to_string(index=False))
