"""Z2 (chantier canaux de transmission, 10 déc. 2026) — relevé des équations de comportement EXÉCUTÉES par le cœur M8 en
configuration p13 : coefficients, erreurs-types, période, élasticités de long terme implicites, paramètres calibrés
(globaux M8/M23/M7) effectivement lus. Aucune modification de src/. Sortie : resultats/z201_equations.json et .md"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src")]
import numpy as np
import m23_regimes as G, m8_modele as M8, m7_equations as E

OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
env = G.Environnement.charger("p13", "part_constante")
mod = env.mod
res = {"spec": {k: (v if isinstance(v, (str, int, float, bool, type(None))) else str(v)) for k, v in M8.SPEC.items()}}
eqs = {}
for k, e in mod.eq.items():
    r = e.res
    keep = [p for p in r.params.index if not (p.startswith("fe_") or p.startswith("tr_"))]
    try:
        nobs = int(r.nobs)
    except Exception:
        nobs = None
    eqs[k] = {"nom": e.nom, "nobs": nobs, "r2": float(getattr(r, "rsquared", np.nan)),
              "coef": {p: [float(r.params[p]), float(r.bse[p]), float(r.tvalues[p])] for p in keep},
              "long_terme": {a: (float(b) if isinstance(b, (int, float, np.floating)) else str(b)) for a, b in e.lr.items()}}
res["equations"] = eqs
ex = env.R["exogenes"]
res["parametres"] = {
    "E.PHILLIPS (gamma)": E.PHILLIPS, "beta_ws = gamma/lambda": mod.beta_ws(), "E.SIGMA_TRAVAIL": E.SIGMA_TRAVAIL,
    "KAPPA_PRIX": M8.KAPPA_PRIX, "MU_IMPORT": M8.MU_IMPORT, "PSI_CHOMAGE": M8.PSI_CHOMAGE, "PSI_TAUX": M8.PSI_TAUX,
    "ASYM_SALAIRES": M8.ASYM_SALAIRES, "OKUN": M8.OKUN, "SIGMA_W": M8.SIGMA_W, "ALPHA_K": M8.ALPHA_K,
    "THETA_TRESORERIE": M8.THETA_TRESORERIE, "THETA_K_ANTICIPATION": M8.THETA_K_ANTICIPATION,
    "THETA_C_PERMANENT": M8.THETA_C_PERMANENT, "THETA_ANTICIPATION": M8.THETA_ANTICIPATION, "RHO_V2 (fermeture_ecart)": ex.fermeture_ecart,
    "fermeture_offre (reference)": ex.fermeture_offre, "theta_import": float(mod.theta) if np.isscalar(mod.theta) else str(mod.theta),
    "ELAST_DELOC_ENERGIE": M8.ELAST_DELOC_ENERGIE, "DELTA_USAGE": E.DELTA_USAGE,
    "CONTENU_IMPORT": E.CONTENU_IMPORT, "comportements_env": ex.comportements,
}
(OUT / "z201_equations.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str))
L = ["# Z2-01 — Équations de comportement exécutées (p13)", ""]
for k, v in eqs.items():
    L += [f"## {k} — {v['nom']} (n = {v['nobs']}, R² = {v['r2']:.2f})", "", "| coef | valeur | e.-t. | t |", "|---|---|---|---|"]
    L += [f"| {p} | {a:.4f} | {b:.4f} | {c:.1f} |" for p, (a, b, c) in v["coef"].items()]
    L += ["", *[f"- {a} : {b if isinstance(b, str) else f'{b:.3f}'}" for a, b in v["long_terme"].items()], ""]
L += ["## Paramètres calibrés lus par M8", "", *[f"- {k} : {v}" for k, v in res["parametres"].items()]]
(OUT / "z201_equations.md").write_text("\n".join(L))
print("\n".join(L))
