"""Lot 0 — contrôle du calage avec reprise (REPRISE_CALAGE) contre le calage complet.

Recalibre la référence d'une configuration avec la reprise, après avoir mis de côté le fichier de cache existant
(calibré par la version complète), puis compare : termes de calage, exogènes calibrées et trajectoire de contrôle.
Usage : python3 labo/reference/l0_reprise_calage.py p5 part_constante
"""
import json, pathlib, pickle, shutil, sys, time
R = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R / "src"), str(R / "tests")]
import numpy as np, pandas as pd
import m23_regimes as G, m8_reference as RF, m8_modele as M8, m7_equations as E

conf, conv = sys.argv[1], sys.argv[2]
M8.configurer_v08(); E.PHILLIPS = E.PHILLIPS_V12; G.CONFIGURATIONS[conf]()
mod = M8.Modele(2022)
spec_cle = {k: v for k, v in M8.SPEC.items() if k not in M8.SPEC_DEFAUTS_V2}
import hashlib
spec_txt = json.dumps(spec_cle, sort_keys=True) + f"|sigma={E.SIGMA_TRAVAIL}"
if E.PHILLIPS != E.PHILLIPS_V12:
    spec_txt += f"|phillips={E.PHILLIPS}"
if conv != "historique":
    spec_txt += f"|depense={conv}"
f = R / "outputs" / f"compte_reference_2022_2047_{hashlib.sha1(spec_txt.encode()).hexdigest()[:8]}.pkl"
assert f.exists(), f
ancien = pickle.loads(f.read_bytes())
sauve = f.with_suffix(".complet.pkl"); shutil.copy(f, sauve); f.unlink()
t0 = time.time()
d = RF.compte_reference(mod, range(2023, 2048), journal=lambda *a: None, convention=conv)
duree = time.time() - t0
def ecart(a, b):
    if isinstance(a, pd.Series):
        x = pd.concat([a, b], axis=1).astype(float)
        return float((x.iloc[:, 0] - x.iloc[:, 1]).abs().max() / max(float(x.abs().max().max()), 1e-12))
    if isinstance(a, pd.DataFrame):
        cols = [c for c in a.columns if c in b.columns and np.issubdtype(a[c].dtype, np.number)]
        return max((ecart(a[c], b[c]) for c in cols), default=0.0)
    return None
out = {"configuration": conf, "convention": conv, "duree_calage_reprise_s": round(duree, 1),
       "calage": {k: ecart(d["exogenes"].calage[k], ancien["exogenes"].calage[k]) for k in ancien["exogenes"].calage},
       "trajectoire_controle": ecart(d["trajectoire_controle"], ancien["trajectoire_controle"])}
out["ecart_max"] = max([v for v in out["calage"].values() if v is not None] + [out["trajectoire_controle"]])
p = R / "labo" / "reference" / f"l0_reprise_calage_{conf}_{conv}.json"
p.write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
