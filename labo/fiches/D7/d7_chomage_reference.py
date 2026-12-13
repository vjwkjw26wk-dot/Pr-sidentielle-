"""D7 — Origine du chômage de référence (pE3) : R0, R2, RD ; u*, effort budgétaire, Z, écart de production."""
import sys, pathlib, pickle
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
OUT = pathlib.Path(__file__).parent / "resultats"
env = G.Environnement.charger("pE3", "part_constante")
ex = env.R["exogenes"]
print([k for k in vars(ex) if "chom" in k or "ustar" in k or "u_" in k or "population_active" in k])
res = {"R0_cal": env.R["trajectoire"]}
for code in ("R0", "R2", "RD"):
    r = G.simuler(env, G.regime_central(code, "centrale"))
    res[code] = r["trajectoire"]; res[code + "_effort"] = r["effort"]
res["exogenes"] = ex
pickle.dump(res, open(OUT / "d7_references.pkl", "wb"))
ans = [2025, 2027, 2030, 2033, 2036, 2040, 2046]
for k in ("R0_cal", "R0", "R2", "RD"):
    b = res[k]
    print(k, pd.DataFrame({"u": b.chomage, "Z%": 100 * b.supplement_demande_fermeture / b.pib, "gap%": b.ecart_production,
                           "solde_prim": b.solde_primaire_pib, "dette": b.dette_pib, "effort": b.impose_effort,
                           "croiss": 100 * np.log(b.pib).diff()}).loc[ans].round(2).to_string())
