"""Assemble les comparaisons E (eF : pC5, pE1, pE3 ; eA : sensibilités φ/p ; eB : commerce, ρ, secteurs, sans Z).
Les exécutions eB/eC de pE3 en première position sont écartées (état global réinitialisé par les traductions)."""
import pandas as pd, pathlib
D = pathlib.Path(__file__).parent / "resultats"
src = {"eF": ["pC5", "pE1", "pE3"], "eA": ["pE1_phi0", "pE1_p0", "pE1_phi50", "pE1_sansZ"],
       "eB": ["pE4", "pE2", "pE3_sansZ", "pE3_r35", "pE2_dm"], "e1": ["pC5_sansZ"]}
V = pd.concat([pd.read_csv(D / f"{n}_variantes.csv").query("conf in @c") for n, c in src.items()])
R = pd.concat([pd.read_csv(D / f"{n}_reference.csv").query("conf in @c") for n, c in src.items()])
ordre = ["pC5", "pE1_phi0", "pE1_p0", "pE1", "pE1_phi50", "pE2_dm", "pE2", "pE3", "pE3_r35", "pE4", "pC5_sansZ", "pE1_sansZ", "pE3_sansZ"]
L = ["# Comparatif E (2046)", ""]
r = R[R.annee == 2046].pivot(index="conf", columns="regime", values=["dette", "chomage", "Z_%PIB", "solde_ext", "residu_s12"]).reindex(ordre)
L += ["## Référence", "", r.round(1).to_markdown(), ""]
for reg, inds in (("R2", ["dette_pt", "PIB_%", "chomage_pt", "Zdev_%PIB", "residu_s12"]), ("RD", ["dette_pt", "PIB_%", "chomage_pt"])):
    for ind in inds:
        x = V[(V.annee == 2046) & (V.regime == reg)].pivot(index="variante", columns="conf", values=ind).reindex(columns=ordre)
        L += [f"## {reg} — {ind}", "", x.round(2).to_markdown(), ""]
x = V[(V.annee == 2046) & (V.regime == "R2") & (V.variante == "le_pen")].set_index("conf")[["emploi_public_k", "emploi_marchand_k"]].reindex(ordre)
L += ["## Le Pen, emploi (milliers, R2)", "", x.round(0).T.to_markdown(), ""]
(D / "e_synthese.md").write_text("\n".join(L))
print("\n".join(L[:12]))
