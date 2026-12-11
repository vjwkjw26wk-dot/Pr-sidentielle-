"""Diagnostic de référence (R2) : solde extérieur et composantes, Z, dette, chômage, résidu comptable, par configuration."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
OUTD = pathlib.Path(__file__).parent / "resultats"
rows = []
for conf in sys.argv[1:]:
    env = G.Environnement.charger(conf, "part_constante")
    for code in ("R2", "RD"):
        b = G.simuler(env, G.regime_central(code, "centrale"))["trajectoire"]
        for t in (2025, 2030, 2036, 2046):
            pn = b.pib_nominal[t]
            d = {"conf": conf, "regime": code, "annee": t, "dette": b.dette_pib[t], "chomage": b.chomage[t],
                 "solde_ext": 100 * b.solde_exterieur[t] / pn, "Z_%PIB": 100 * b.supplement_demande_fermeture[t] / b.pib[t],
                 "residu": residu(b)[t], "residu_s12": residu_s12(b)[t], "croiss_pib_moy": 100 * np.log(b.pib[t] / b.pib[t - 5]) / 5 if (t - 5) in b.index else np.nan}
            d["rev_prim"] = 100 * b.revenus_primaires_nets[t] / pn
            d["solde_biens_services"] = d["solde_ext"] - d["rev_prim"]
            d["X_%PIBnom"] = 100 * b.px[t] * b.x[t] / pn
            d["croiss_X_moy"] = 100 * np.log(b.x[t] / b.x[t - 5]) / 5 if (t - 5) in b.index else np.nan
            d["croiss_M_moy"] = 100 * np.log(b.m[t] / b.m[t - 5]) / 5 if (t - 5) in b.index else np.nan
            rows.append(d)
    print(conf, "fait", flush=True)
df = pd.DataFrame(rows); nom = "ref_" + "_".join(sys.argv[1:])
df.to_csv(OUTD / f"{nom}.csv", index=False)
print(df.round(2).to_string())
