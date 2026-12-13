"""AUD-12 — formation de Z dans la référence (pG2), sans modifier la référence publiée.
La référence ferme sur l'écart de production (mode « production ») : Z_t = Z_{t−1} − ρ·écart_{t−1} (intégral, ρ = 0,20)
+ θ·Δpotentiel_{t−1} (anticipation, θ = 0,75). Variantes de RÉFÉRENCE (non publiées, ex modifié par variante_env) :
régimes R0 / R2 / RD ; ρ = 0 (Z figé au niveau calé) ; u* exogène constant à 7,5 % ; θ = 0."""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import numpy as np, pandas as pd
import m23_regimes as G, m8_modele as M8
OUT = pathlib.Path(__file__).parent / "resultats"
env = G.Environnement.charger("pG2", "part_constante")
def v_rho0(mod, ex): ex.fermeture_offre = 0.0
def v_ustar(mod, ex): ex.chomage_structurel = ex.chomage_structurel.where(ex.chomage_structurel.index <= 2026, 7.5)
def v_theta0(mod, ex):
    ex.comportements = dict(getattr(ex, "comportements", None) or {}); ex.comportements["THETA_ANTICIPATION"] = 0.0
CAS = {"R2": ("R2", None), "R0": ("R0", None), "RD": ("RD", None), "R2_rho0": ("R2", v_rho0),
       "R2_ustar75": ("R2", v_ustar), "R2_theta0": ("R2", v_theta0)}
T, rows = {}, []
pub = G.simuler(env, G.regime_central("R2", "centrale"))["trajectoire"]
for nom, (reg, ve) in CAS.items():
    b = G.simuler(env, G.regime_central(reg, "centrale"), variante_env=ve)["trajectoire"]; T[nom] = b
    pa = b.emploi / (1 - b.chomage / 100); us = 100 * (1 - b.emploi_structurel / pa)
    for t in range(2024, 2048):
        rows.append({"cas": nom, "annee": t, "Z_%PIB": 100 * b.supplement_demande_fermeture[t] / b.pib[t],
                     "dZ_pt": 100 * (b.supplement_demande_fermeture[t] / b.pib[t] - b.supplement_demande_fermeture[t - 1] / b.pib[t - 1]),
                     "ecart_production_%": b.ecart_production[t], "chomage": b.chomage[t], "u_etoile": us[t],
                     "ecart_u_ustar": b.chomage[t] - us[t], "effort_%PIB": float(b.impose_effort[t]) if "impose_effort" in b else np.nan,
                     "dette": b.dette_pib[t], "croissance_%": 100 * np.log(b.pib[t] / b.pib[t - 1]),
                     "croissance_potentiel_%": 100 * np.log(b.pib_potentiel[t] / b.pib_potentiel[t - 1]),
                     "population_active": pa[t], "conso_%PIB": 100 * b.c[t] / b.pib[t],
                     "solde_ext_%PIB": 100 * b.solde_exterieur[t] / b.pib_nominal[t]})
    print(nom, "fait", flush=True)
# contrôle : la référence publiée est reproduite
assert float((T["R2"].pib - pub.pib).abs().max()) < 1e-6
pickle.dump(T, open(OUT / "a205_traj.pkl", "wb"))
D = pd.DataFrame(rows); D.to_csv(OUT / "a205_reference_Z.csv", index=False)
pd.set_option("display.width", 230)
print(D[D.annee.isin([2025, 2027, 2030, 2033, 2036, 2041, 2046])][["cas", "annee", "Z_%PIB", "ecart_production_%", "chomage", "u_etoile", "ecart_u_ustar", "effort_%PIB", "dette", "croissance_%", "croissance_potentiel_%"]].round(2).to_string(index=False))
