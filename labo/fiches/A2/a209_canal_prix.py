"""Mandat Z (14 déc. 2026) — test exploratoire : part de l'écart de production de R2 absorbable par le canal
prix-compétitivité existant (pente κ des prix de VA non industriels sur l'écart de production). Référence R2 pG2
publiée ; variantes à effort R2 imposé, avec ou sans fermeture (ρ = 0,2 / 0), κ = 0,10 (central), 0,30, 0,50.
Expérimental : aucune modification du modèle ni des résultats publiés."""
import sys, pathlib
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import numpy as np, pandas as pd
import m23_regimes as G
OUT = pathlib.Path(__file__).parent / "resultats"
env = G.Environnement.charger("pG2", "part_constante"); reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg); b = r["trajectoire"]
rows = []
for rho in (0.2, 0.0):
    for kap in (0.10, 0.30, 0.50):
        def v(mod, ex, rho=rho, kap=kap):
            ex.fermeture_offre = rho; ex.kappa_prix = kap
        a = G.simuler(env, reg, effort_impose=r["effort"], variante_env=v)["trajectoire"]
        for t in (2030, 2036, 2046):
            rows.append({"rho": rho, "kappa": kap, "annee": t, "Z_%PIB": 100 * a.supplement_demande_fermeture[t] / a.pib[t],
                         "ecart_production": float(a.ecart_production[t]), "PIB_vs_ref_%": 100 * np.log(a.pib[t] / b.pib[t]),
                         "prix_conso_vs_ref_%": 100 * np.log(a.pc[t] / b.pc[t]), "export_vs_ref_%": 100 * np.log(a.x[t] / b.x[t]),
                         "import_vs_ref_%": 100 * np.log(a.m[t] / b.m[t]), "solde_ext_%PIB": 100 * a.solde_exterieur[t] / a.pib_nominal[t],
                         "taux_epargne": float(a.taux_epargne[t]), "dette": float(a.dette_pib[t])})
        pd.DataFrame(rows).to_csv(OUT / "a209_canal_prix.csv", index=False)
        print(rho, kap, "fait", flush=True)
