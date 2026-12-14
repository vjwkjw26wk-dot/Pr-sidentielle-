"""Mandat Z5 (14 déc. 2026) — représentations comptables de la fermeture Z sous pAC1 (Z historique, R2, effort central
imposé). K0 actuel (« secteurs_total » : 100 % consommation des ménages, sans revenu, taxée) ; K1 sans contrepartie
(résidu explicite : demande servie à la production, attribuée à aucun agent) ; K2 « exterieur » (écart Zdev en
exportations nettes ; Z de référence non attribué) ; K3 K0 sans fiscalité sur Z ; K4 K0 + vecteur cohérent (100 %
consommation en volume) ; K5 « secteurs » (seul Zdev attribué aux ménages). Contrôle : identité
Σ capacités de financement des secteurs = solde extérieur (résidu en % du PIB)."""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/C")]
import numpy as np, pandas as pd
from c_commun import programmes, residu_s12
PROGS = {k: v for k, v in programmes().items() if k in ("melenchon", "le_pen", "philippe")}
import m23_regimes as G
OUT = pathlib.Path(__file__).parent / "resultats"
K = {"K0_actuel_menages": {}, "K1_residu_explicite": {"fermeture_comptable": False}, "K2_exterieur": {"fermeture_comptable": "exterieur"},
     "K3_sans_fiscalite": {"fermeture_sans_fiscalite": True}, "K4_vecteur_coherent": {"fermeture_vecteur_coherent": True},
     "K5_secteurs_ecart": {"fermeture_comptable": "secteurs"}}
env = G.Environnement.charger("pAC1", "part_constante"); reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg); EFF = r["effort"]; SAUV = dict(env.spec)
def ind(x, t):
    return {"Z_%PIB": 100 * x.supplement_demande_fermeture[t] / x.pib[t], "conso_c_z_%PIB": 100 * x.conso_fermeture[t] * x.pc[t] / x.pib_nominal[t],
            "RDB_reel": x.rdb[t] / x.pc[t], "conso_totale": x.c[t] + x.conso_fermeture[t], "taux_epargne": x.taux_epargne[t],
            "TVA_etc_%PIB": 100 * x.tva_etc[t] / x.pib_nominal[t], "recettes_%PIB": 100 * x.recettes[t] / x.pib_nominal[t],
            "pib": x.pib[sorted(x.index)[-1] if False else t], "pib_nominal": x.pib_nominal[t], "solde_ext_%PIB": 100 * x.solde_exterieur[t] / x.pib_nominal[t],
            "residu_identite_%PIB": float(residu_s12(x)[t]), "dette": x.dette_pib[t], "chomage": x.chomage[t]}
rows, TR = [], {}
for nom, sp in K.items():
    env.spec.update(sp)
    b = G.simuler(env, reg, effort_impose=EFF)["trajectoire"]; TR[(nom, "reference")] = b
    for t in (2036, 2046):
        rows.append({"representation": nom, "cas": "reference", "annee": t, **ind(b, t)})
    for p, prog in PROGS.items():
        a = G.simuler(env, reg, prog, effort_impose=EFF, ref_traj=b)["trajectoire"]; TR[(nom, p)] = a
        for t in (2036, 2046):
            ia, ib = ind(a, t), ind(b, t)
            d = {k: ia[k] - ib[k] for k in ia}
            d.update({"PIB_%": 100 * np.log(ia["pib"] / ib["pib"]), "RDB_reel_%": 100 * np.log(ia["RDB_reel"] / ib["RDB_reel"]),
                      "conso_totale_%": 100 * np.log(ia["conso_totale"] / ib["conso_totale"])})
            rows.append({"representation": nom, "cas": p, "annee": t, **d})
    env.spec.clear(); env.spec.update(SAUV)
    pd.DataFrame(rows).to_csv(OUT / "z501_comptabilite.csv", index=False); pickle.dump(TR, open(OUT / "z501_traj.pkl", "wb"))
    print(nom, round(b.dette_pib[2046], 2), round(b.taux_epargne[2046], 2), {p: round(TR[(nom, p)].dette_pib[2046] - b.dette_pib[2046], 2) for p in PROGS}, flush=True)
