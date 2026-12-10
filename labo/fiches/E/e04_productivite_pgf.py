"""Chantier E — E-A7 : transmission à M8 d'une productivité PAR TÊTE (M36 : politique d'éducation ; Exogenes.productivite).
Contre-hypothèse : M8 ajoute la série au log du PIB potentiel comme une PGF neutre (base_f = α ln K + (1−α) ln n* + cum),
alors que M36 la calcule comme un gain par tête « avec un capital qui s'ajuste » : à long terme, le potentiel par emploi
structurel augmente de cum/(1−α) ≈ 1,54 × cum et non de cum (même défaut que IMM-RT-04, corrigé dans m29 seulement).
Test : choc de niveau +1 % et politique d'éducation de M36 (+10 pts de diplômés du supérieur dès 2030), p8 + R2 lot 1.
Indicateur : Δ ln(PIB potentiel / emploi structurel) et Δ ln(PIB / emploi) rapportés à la productivité transmise."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import outils_e as O
import m36_competences as C
ALPHA = 0.35
out = {}
pol = C.productivite_politique_education(10.0, 2030)
for nom, f, cum in (("niveau_+1%", O.choc_productivite(0.01), lambda t: 0.01),
                    ("education_+10pts", lambda mod, ex: setattr(ex, "productivite", pol.copy()), lambda t: float(pol.loc[:t].sum()))):
    a, b = O.evaluer(f, nom=nom)
    rows = {}
    for t in (2030, 2036, 2041, 2046):
        dpot = np.log(b.pib_potentiel[t] / b.emploi_structurel[t]) - np.log(a.pib_potentiel[t] / a.emploi_structurel[t])
        dobs = np.log(b.pib[t] / b.emploi[t]) - np.log(a.pib[t] / a.emploi[t])
        dk = np.log(b.capital_marchand[t] / a.capital_marchand[t]); dy = np.log(b.pib_potentiel[t] / a.pib_potentiel[t])
        c = cum(t)
        rows[t] = {"productivite_transmise_%": 100 * c, "d_ln_pot_par_emploi_struct_%": 100 * dpot,
                   "ratio_pot": dpot / c if c else None, "d_ln_pib_par_emploi_%": 100 * dobs, "ratio_obs": dobs / c if c else None,
                   "d_ln_K_%": 100 * dk, "d_ln_pot_%": 100 * dy, "dette_pt": float(b.dette_pib[t] - a.dette_pib[t])}
    out[nom] = rows
    print(nom); print(pd.DataFrame(rows).T.round(3).to_string())
out["ratio_theorique_long_terme_PGF"] = 1 / (1 - ALPHA)
(pathlib.Path(__file__).resolve().parent / "resultats" / "e04_productivite_pgf.json").write_text(json.dumps(out, indent=1, default=float))
