"""Phase G — contrôle 1 : effet potentiel des mesures absentes quantifiables (sensibilités, NON intégrées à A1).
P09 (Le Pen) : économies de retraite 17,5 Md€ (fourchette 15-20, mesures non détaillées) → prestations −17,5 Md€ (euros
2032, montée linéaire 2028-2032, indexées sur les prix ensuite) [H canal].
H04 (Philippe) : +20 % de salaire des enseignants ≈ 2 × 3,64 Md€ (chiffrage d'un amendement pour +10 %, PLF 2026) =
7,3 Md€ → revenu versé aux ménages (canal ajust_prestations, approximation : rémunération publique sans effet volume) [H].
Sorties : resultats/g08_omissions.csv."""
import sys, pathlib, copy
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import g_commun as K
import numpy as np, pandas as pd
OUT = pathlib.Path(__file__).parent / "resultats"
CAS = {"P09_le_pen": ("le_pen", -17_500.0), "H04_philippe": ("philippe", 7_300.0), "P09_bas": ("le_pen", -15_000.0), "P09_haut": ("le_pen", -20_000.0)}
env, reg, eff = K.charger(); c = K.conf("A1"); v = K.variante_env(c); sauv = K.appliquer_spec(env, c)
b = K.G.simuler(env, reg, effort_impose=eff, variante_env=v)["trajectoire"]
import pickle
A = pickle.load(open(OUT / "g01_A1.pkl", "rb"))
rows = []
for nom, (p, md) in CAS.items():
    tr = copy.deepcopy(K.traduction(p, c)); ec = tr["ecarts"]
    idx = b.pc / b.pc[2032]
    extra = pd.Series({t: (md * min(1.0, (t - 2027) / 5) * float(idx.get(t, 1.0)) if t >= 2028 else 0.0) for t in range(2019, 2048)})
    mode, s = ec.get("ajust_prestations", ("difference", pd.Series(0.0, index=extra.index)))
    ec["ajust_prestations"] = (mode, s.reindex(extra.index).fillna(0.0) + extra)
    a = K.G.simuler(env, reg, K.P.programme(tr), effort_impose=eff, ref_traj=b, variante_env=v)["trajectoire"]
    for t in (2031, 2036, 2046):
        a0 = A[p]
        rows.append({"cas": nom, "programme": p, "montant_Md€_2032": md / 1e3, "annee": t,
                     "d_dette_pt": (a.dette_pib[t] - a0.dette_pib[t]), "d_PIB_%": 100 * np.log(a.pib[t] / a0.pib[t]),
                     "d_emploi_k": a.emploi[t] - a0.emploi[t], "d_solde_pt": a.solde_pib[t] - a0.solde_pib[t]})
    print(nom, [round(r["d_dette_pt"], 2) for r in rows[-3:]], flush=True)
env.spec.clear(); env.spec.update(sauv)
pd.DataFrame(rows).to_csv(OUT / "g08_omissions.csv", index=False, float_format="%.4g")
