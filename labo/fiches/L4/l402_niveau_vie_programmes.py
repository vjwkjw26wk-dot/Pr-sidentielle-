"""Lot 4 : niveau de vie élargi par décile des trois programmes (pE8, R2) — effet monétaire statique (microsimulation
M10 de la traduction) + services publics (M43, à partir des trajectoires de M8)."""
import sys, pathlib, pickle
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "src"))
import numpy as np, pandas as pd, m43_niveau_vie_elargi as M43
R = pathlib.Path(__file__).resolve().parents[2]
T = pickle.load(open(R / "fiches" / "D8" / "resultats" / "d8_traj_pE8.pkl", "rb"))
tr = pickle.load(open("/tmp/trads.pkl", "rb"))
b = T[("pE8", "reference")]
base = M43.niveau_vie_elargi_base()
rows = []
for pn in ("melenchon", "le_pen", "philippe"):
    a = T[("pE8", pn)]
    di = tr[pn][0]["distribution"]
    dist = pd.DataFrame(di).set_index("decile") if di else None   # Philippe : microsimulation non disponible
    for t in (2030, 2036, 2046):
        S = M43.services_par_decile(a, b, t, tr[pn][0]["curseurs"])
        for d in range(1, 11):
            mon = float(dist.loc[d, "variation_euros_par_uc"]) if dist is not None else np.nan
            nv = float(pd.DataFrame(tr["melenchon"][0]["distribution"]).set_index("decile").loc[d, "niveau_de_vie_moyen"])
            rows.append({"programme": pn, "annee": t, "decile": d, "monetaire_statique_€uc": mon,
                         "services_€uc": float(S.loc[d].sum()), "dont_enseignement": float(S.loc[d].get("enseignement", 0)),
                         "dont_sante": float(S.loc[d].get("sante", 0)), "dont_collectif": float(S.loc[d].get("depenses_collectives", 0)),
                         "elargi_€uc": mon + float(S.loc[d].sum()),
                         "elargi_%": 100 * (np.nan_to_num(mon) + float(S.loc[d].sum())) / (nv + float(base.loc[d])),
                         "services_%": 100 * float(S.loc[d].sum()) / (nv + float(base.loc[d])),
                         "dG_volume_Md€2023": M43.variation_volume(a, b, t) / 1e3})
D = pd.DataFrame(rows)
OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
D.to_csv(OUT / "l402_niveau_vie_programmes.csv", index=False)
print(D[D.annee == 2036].pivot(index="decile", columns="programme", values=["monetaire_statique_€uc", "services_€uc", "services_%", "elargi_%"]).round(1).to_string())
print(D.groupby(["programme", "annee"])["dG_volume_Md€2023"].first().round(1))
