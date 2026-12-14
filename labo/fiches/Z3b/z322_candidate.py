"""Arbitrage Z3b — architecture candidate (A, avec Z) : « autres dépenses » en volume d'ancrage × prix, au lieu du PIB
nominal ; rémunérations publiques : règle actuelle, lien au salaire privé en sensibilité (θ = 0,25 ; 0,5).
Ancrage = référence centrale (pG2, R2, effort central imposé). Trajectoires sauvegardées pour la réconciliation (z323).
Usage : z322 C0 C1 ..."""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo/fiches/C")]
import numpy as np, pandas as pd
from c_commun import programmes
PROGS = {k: v for k, v in programmes().items() if k in ("melenchon", "le_pen", "philippe")}
import m23_regimes as G, m8_modele as M8
OUT = pathlib.Path(__file__).parent / "resultats"
CONFS = {"C0_central": {},
         "C1_autres_volume_prix_PIB": {"regle_autres_depenses": "prix_pib"},
         "C1s1_investissement_prix_FBCF": {"regle_autres_depenses": "desagregee", "autres_depenses_parts": {"prix_fbcf": 0.375, "prix_pib": 0.625}},
         "C1s2_transferts_courants_PIB_nominal": {"regle_autres_depenses": "desagregee", "autres_depenses_parts": {"pib_nominal": 0.275, "prix_pib": 0.725}},
         "C2_C1_theta025": {"regle_autres_depenses": "prix_pib", "regle_salaire_public_theta": 0.25},
         "C2_C1_theta05": {"regle_autres_depenses": "prix_pib", "regle_salaire_public_theta": 0.5}}
env = G.Environnement.charger("pG2", "part_constante"); reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg); central = r["trajectoire"]; EFF = r["effort"]
TR = {"central": central}
for nom in sys.argv[1:]:
    regles = CONFS[nom]
    def v(mod, ex, regles=regles):
        ex._ancrage_fp = central; M8.SPEC.update(regles)
    b = G.simuler(env, reg, effort_impose=EFF, variante_env=v)["trajectoire"]; TR[(nom, "reference")] = b
    assert abs(b.dette_pib[2046] - central.dette_pib[2046]) < 1e-3, "référence : ancrage non respecté"
    for p, prog in PROGS.items():
        TR[(nom, p)] = G.simuler(env, reg, prog, effort_impose=EFF, ref_traj=b, variante_env=v)["trajectoire"]
    if nom == "C0_central":
        assert abs(TR[(nom, "melenchon")].dette_pib[2046] - b.dette_pib[2046] - 22.24) < 0.05
    pickle.dump(TR, open(OUT / f"z322_traj_{'_'.join(sys.argv[1:])}.pkl", "wb"))
    print(nom, {p: round(TR[(nom, p)].dette_pib[2046] - b.dette_pib[2046], 2) for p in PROGS}, flush=True)
