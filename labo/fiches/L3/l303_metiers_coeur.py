"""Lot 3 : inadéquations de métiers branchées sur le chômage structurel (M45), deux passes, configuration pF5.
Pour chaque programme : passe 1, indice I (M37) sur l'emploi par branche simulé de la variante et de la référence,
décalage de u*, passe 2. Compare aux résultats de pF4 (sans le mécanisme)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
import m37_metiers as C37, m45_metiers_coeur as M45
OUT = pathlib.Path(__file__).parent / "resultats"
progs = programmes()
env = G.Environnement.charger("pF5", "part_constante")
reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg); b = r["trajectoire"]
i_ref = M45.indice(C37.emploi_branches_depuis_modele(env.mod, b))
rows = []
for pn in ("melenchon", "le_pen", "philippe"):
    pg = progs[pn]
    a1 = G.simuler(env, reg, pg, effort_impose=r["effort"], ref_traj=b)["trajectoire"]
    i_var = M45.indice(C37.emploi_branches_depuis_modele(env.mod, a1))
    aj = M45.ajout_ustar(i_var, i_ref)
    pg2 = G.Programme(pn + "_metiers", lambda mod, ex, pg=pg, aj=aj: (pg.appliquer(mod, ex), setattr(ex, "ustar_ajout", aj)))
    a2 = G.simuler(env, reg, pg2, effort_impose=r["effort"], ref_traj=b)["trajectoire"]
    for t in (2030, 2036, 2046):
        rows.append({"programme": pn, "annee": t, "I_ref": i_ref.get(t), "I_var": i_var.get(t), "delta_ustar_pt": aj.get(t, 0.0),
                     "dette_passe1": a1.dette_pib[t] - b.dette_pib[t], "dette_passe2": a2.dette_pib[t] - b.dette_pib[t],
                     "PIB_passe1": 100 * np.log(a1.pib[t] / b.pib[t]), "PIB_passe2": 100 * np.log(a2.pib[t] / b.pib[t]),
                     "chomage_passe1": a1.chomage[t] - b.chomage[t], "chomage_passe2": a2.chomage[t] - b.chomage[t]})
    pd.DataFrame(rows).to_csv(OUT / "l303_metiers_coeur.csv", index=False)
    print(pn, "fait", flush=True)
print(pd.DataFrame(rows).round(3).to_string())
