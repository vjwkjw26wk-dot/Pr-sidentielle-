"""Étape 1 du mandat Z — configurations expérimentales prix-salaires sur les références R0, R2, RD (pG2).
Chaque variante est simulée à l'effort budgétaire de SA référence centrale (effort imposé), avec la fermeture
(ρ = 0,2) ou sans (ρ = 0). Aucune modification du code du modèle : surcharges d'exécution (ex.kappa_prix,
ex.comportements["ASYM_SALAIRES"], E.PHILLIPS) dans variante_env. Usage : python3 z102_configurations.py R2 [R0 ...]"""
import sys, pathlib
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import numpy as np, pandas as pd
import m23_regimes as G, m8_modele as M8
OUT = pathlib.Path(__file__).parent / "resultats"
SPECS = {   # nom : (κ prix, ASYM, γ salaires par point de chômage)
    "C0_actuelle": (0.10, 0.5, -0.0025),
    "P1_kappa020": (0.20, 0.5, -0.0025),
    "W1_sans_asym": (0.10, 1.0, -0.0025),
    "W2_gamma066": (0.10, 1.0, -0.0066),
    "W3_gamma100": (0.10, 1.0, -0.0100),
    "PW_kappa020_gamma066": (0.20, 1.0, -0.0066),
    "X_kappa050_expl": (0.50, 0.5, -0.0025),
}
env = G.Environnement.charger("pG2", "part_constante")
rows = []
for R in sys.argv[1:]:
    reg = G.regime_central(R, "centrale")
    r = G.simuler(env, reg); b = r["trajectoire"]
    for nom, (kap, asym, gam) in SPECS.items():
        for rho in ((0.2, 0.0) if R == "R2" else (0.0,)):
            def v(mod, ex, kap=kap, asym=asym, gam=gam, rho=rho):
                ex.fermeture_offre = rho; ex.kappa_prix = kap
                ex.comportements = {**(getattr(ex, "comportements", None) or {}), "ASYM_SALAIRES": asym}
                M8.E.PHILLIPS = gam
            a = G.simuler(env, reg, effort_impose=r["effort"], variante_env=v)["trajectoire"]
            lg = lambda x, y, t: 100 * np.log(x[t] / y[t])  # noqa: E731
            for t in (2030, 2036, 2046):
                infl = 100 * np.log(a.pc[t] / a.pc[t - 1]); infl_b = 100 * np.log(b.pc[t] / b.pc[t - 1])
                rows.append({"ref": R, "spec": nom, "rho": rho, "annee": t,
                             "Z_%PIB": 100 * a.supplement_demande_fermeture[t] / a.pib[t],
                             "ecart_production": float(a.ecart_production[t]), "PIB_vs_ref_%": lg(a.pib, b.pib, t),
                             "PIB_nominal_vs_ref_%": lg(a.pib_nominal, b.pib_nominal, t),
                             "prix_conso_vs_ref_%": lg(a.pc, b.pc, t), "inflation": infl, "inflation_ref": infl_b,
                             "salaire_nominal_vs_ref_%": lg(a.salaire, b.salaire, t),
                             "salaire_reel_vs_ref_%": lg(a.salaire, b.salaire, t) - lg(a.pc, b.pc, t),
                             "emploi_k": float(a.emploi[t] - b.emploi[t]), "chomage": float(a.chomage[t]),
                             "export_vs_ref_%": lg(a.x, b.x, t), "import_vs_ref_%": lg(a.m, b.m, t),
                             "solde_ext_%PIB": 100 * a.solde_exterieur[t] / a.pib_nominal[t],
                             "recettes_%PIB": 100 * a.recettes[t] / a.pib_nominal[t],
                             "taux_epargne": float(a.taux_epargne[t]), "dette": float(a.dette_pib[t]),
                             "ref_dette": float(b.dette_pib[t]), "ref_ecart_production": float(b.ecart_production[t])})
            pd.DataFrame(rows).to_csv(OUT / f"z102_{'_'.join(sys.argv[1:])}.csv", index=False)
            print(R, nom, rho, "fait", flush=True)
