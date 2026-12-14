"""Phase G — part du pôle public bancaire (L33 : 100 Md€/an d'investissement hors APU, canal autres_investissements)
dans les résultats de Mélenchon sous A1 : programme complet sans ce canal (sensibilité, non intégrée)."""
import sys, pathlib, copy, pickle
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import g_commun as K
import numpy as np, pandas as pd
OUT = pathlib.Path(__file__).parent / "resultats"
env, reg, eff = K.charger(); c = K.conf("A1"); v = K.variante_env(c); sauv = K.appliquer_spec(env, c)
b = K.G.simuler(env, reg, effort_impose=eff, variante_env=v)["trajectoire"]
A = pickle.load(open(OUT / "g01_A1.pkl", "rb"))["melenchon"]
tr = copy.deepcopy(K.traduction("melenchon", c)); print("autres_investissements", tr["ecarts"]["autres_investissements"][0], float(tr["ecarts"]["autres_investissements"][1][2036]))
del tr["ecarts"]["autres_investissements"]
a = K.G.simuler(env, reg, K.P.programme(tr), effort_impose=eff, ref_traj=b, variante_env=v)["trajectoire"]
rows = []
for t in (2031, 2036, 2046):
    for nom, x in (("complet", A), ("sans_pole_public", a)):
        rows.append({"version": nom, "annee": t, "dette_pt": x.dette_pib[t] - b.dette_pib[t], "PIB_%": 100 * np.log(x.pib[t] / b.pib[t]),
                     "emploi_k": x.emploi[t] - b.emploi[t], "fbcf_%": 100 * np.log(x.fbcf[t] / b.fbcf[t]), "rdb_reel_%": 100 * np.log(x.rdb[t] / x.pc[t] / (b.rdb[t] / b.pc[t]))})
d = pd.DataFrame(rows); d.to_csv(OUT / "g14_pole_public.csv", index=False, float_format="%.3f"); print(d.round(2).to_string(index=False))
