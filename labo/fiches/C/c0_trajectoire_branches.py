"""Chantier C — extraction de l'emploi par branche de la trajectoire de référence du cœur (M8).

Configuration de travail (AGENTS_DEC2026) : Environnement p8 « part_constante » + regime_lot1("R2").
Sortie : resultats/c0_emploi_branches_p8R2.csv — emploi (milliers) des 25 branches marchandes (H[b]["n"]), emploi non
marchand total, emploi total et population active, de B-12 à 2047 (historique observé jusqu'à l'année de base).
Lecture seule du cœur : aucune modification de M8/M23.
"""
import pathlib, sys, time
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src")]
import pandas as pd
import m23_regimes as G
import m7_series as S

t0 = time.time()
env = G.Environnement.charger("p8", "part_constante")
ref = G.simuler(env, G.regime_lot1("R2"))
traj = ref["trajectoire"]
mod = env.mod
ans = sorted(set(mod.H[S.BRANCHES[0]]["n"].keys()))
ans = [t for t in ans if t >= mod.B - 12]
d = pd.DataFrame({b: {t: float(mod.H[b]["n"][t]) for t in ans} for b in S.BRANCHES})
d.index.name = "annee"
d["NM_total"] = traj.emploi_non_marchand.reindex(d.index)
d.loc[d.index <= mod.B, "NM_total"] = float(mod.n_nm0) if hasattr(mod, "n_nm0") else None
d["emploi_total"] = traj.emploi.reindex(d.index)
d["population_active"] = pd.Series(env.R["exogenes"].population_active).reindex(d.index)
d["chomage"] = traj.chomage.reindex(d.index)
nm = mod._preparer_nm()
for k, v in nm.items():
    d.loc[:, f"nm_n0_{k}"] = v["n0"]; d.loc[:, f"nm_g_{k}"] = v["g"]
out = pathlib.Path(__file__).parent / "resultats" / "c0_emploi_branches_p8R2.csv"
d.to_csv(out)
print(d[["NM_total", "emploi_total", "population_active", "chomage"]].round(1).to_string())
print("durée", round(time.time() - t0), "s")
