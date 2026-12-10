"""Chantier E — E-C3 : dépenses liées à l'âge (p7) absorbées par le calage ?
Le calage de la référence vise la croissance du PIB chaque année jusqu'à l'horizon (FMI 2026-2031, puis emploi × 0,7 %).
Contre-hypothèse : la consommation publique supplémentaire liée au vieillissement (p7) n'a aucun effet sur le PIB de la
référence par construction : elle est compensée par des termes de calage plus bas sur l'investissement et les
exportations (éviction imposée, non modélisée). Test : comparer p6 et p7 (mêmes autres hypothèses) : PIB, consommation
publique, termes de calage cumulés de l'investissement et des exportations, dette."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import outils_e as O
out = {}
e6, e7 = O.env("p6"), O.env("p7")
a, b = e6.R["trajectoire"], e7.R["trajectoire"]
c6, c7 = e6.R["exogenes"].calage, e7.R["exogenes"].calage
for t in (2030, 2036, 2046):
    out[t] = {"pib_%": 100 * float(b.pib[t] / a.pib[t] - 1),
              "conso_publique_volume_%": 100 * float(e7.R["exogenes"].conso_publique[t] / e6.R["exogenes"].conso_publique[t] - 1),
              "calage_invest_cumule_pt": 100 * float(c7["investissement"].loc[:t].sum() - c6["investissement"].loc[:t].sum()),
              "calage_x_cumule_pt": 100 * float(c7["x"].loc[:t].sum() - c6["x"].loc[:t].sum()),
              "calage_c_cumule_pt": 100 * float(c7["c"].loc[:t].sum() - c6["c"].loc[:t].sum()),
              "fbcf_%": 100 * float(b.fbcf[t] / a.fbcf[t] - 1), "x_%": 100 * float(b.x[t] / a.x[t] - 1),
              "dette_pt": float(b.dette_pib[t] - a.dette_pib[t])}
print(pd.DataFrame(out).T.round(3).to_string())
(pathlib.Path(__file__).resolve().parent / "resultats" / "e06_vieillissement_calage.json").write_text(json.dumps(out, indent=1))
