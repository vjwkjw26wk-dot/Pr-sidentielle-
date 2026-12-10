"""Z2-05 (chantier Z2) — cohérence sectorielle de la RÉFÉRENCE p13 (R2 centrale) : facteur commun des parts importées φ,
produits dont la part importée atteint la borne 1 (production intérieure réduite aux seules exportations), capital,
taux d'investissement et utilisation implicite des capacités par branche (2025 → 2046). Sortie : resultats/z205_*.md|json"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R / "labo/fiches/Z2"), str(R / "labo/fiches/E")]
import numpy as np, pandas as pd
import m23_regimes as G
import z202_canaux_chocs as Z

OUT = pathlib.Path(__file__).parent / "resultats"
env = Z.env(); mod = env.mod
out = {}
for code in ("R0", "R2"):
    r = G.simuler(env, G.regime_central(code, "centrale")); a = r["trajectoire"]; H = mod.H
    phi = a.phi
    P = mod.P
    conc = np.asarray(mod.concurrent, dtype=float)
    rows = []
    for t in (2025, 2031, 2036, 2041, 2046):
        ph = float(phi[t]); phi_p = 1 + (ph - 1) * conc
        sh_c = mod.part_imp["C"] * phi_p; sh_ci = mod.part_imp_ci * phi_p[:, None]
        w = mod.Atot * mod.x0[None, :]                       # consommations intermédiaires de base (produit × branche)
        ci_sat = (w * (sh_ci >= 1)).sum(axis=1) / np.maximum(w.sum(axis=1), 1e-9)
        sat = [p for p, s1, s2 in zip(P, sh_c, ci_sat) if s1 >= 1 and s2 >= 0.99]
        rows.append({"annee": t, "phi": ph, "nb_produits_sature_C_et_CI": len(sat), "produits": sat,
                     "part_importee_C_moy": float(np.clip(sh_c, 0, 1).mean()), "M_pib": float(a.m[t] / a.pib[t])})
    br = []
    for b in mod.BR:
        delta = 1 - (mod.hist[b].k[mod.B] - mod.hist[b].i[mod.B]) / mod.hist[b].k[mod.B - 1]
        q25, q46 = H[b]["q"][2025], H[b]["q"][2046]; k25, k46 = H[b]["k"][2024], H[b]["k"][2045]
        br.append({"branche": b, "g_q_%an": 100 * np.log(q46 / q25) / 21, "g_k_%an": 100 * np.log(k46 / k25) / 21,
                   "dln_KQ_%": 100 * (np.log(k46 / k25) - np.log(q46 / q25)), "IK_2046_%": 100 * H[b]["i"][2046] / H[b]["k"][2045],
                   "delta_%": 100 * delta, "dln_n_%": 100 * np.log(H[b]["n"][2046] / H[b]["n"][2025]),
                   "tuc_2046": float(mod._tuc(b, 2046, q46, H)) if b in mod.tuc_B else np.nan, "tuc_2025": float(mod._tuc(b, 2025, q25, H)) if b in mod.tuc_B else np.nan})
    out[code] = {"phi": rows, "branches": br}
(OUT / "z205_reference_branches.json").write_text(json.dumps(out, indent=0, ensure_ascii=False, default=float))
L = ["# Z2-05 — Cohérence sectorielle de la référence p13", ""]
for code, v in out.items():
    L += [f"## {code} : facteur commun des parts importées", "", "| année | φ | produits saturés (part importée = 1 en C et CI) | M/PIB vol. |", "|---|---|---|---|"]
    L += [f"| {x['annee']} | {x['phi']:.3f} | {x['nb_produits_sature_C_et_CI']} : {', '.join(x['produits'])} | {x['M_pib']:.3f} |" for x in v["phi"]]
    L += ["", f"## {code} : branches 2025 → 2046", "", "| branche | g VA %/an | g K %/an | Δln K/Q % | I/K 2046 % | δ % | Δln emploi % | TUC 2025 | TUC 2046 |", "|---|---|---|---|---|---|---|---|---|"]
    L += [f"| {x['branche']} | {x['g_q_%an']:+.2f} | {x['g_k_%an']:+.2f} | {x['dln_KQ_%']:+.1f} | {x['IK_2046_%']:.1f} | {x['delta_%']:.1f} | {x['dln_n_%']:+.1f} | {x['tuc_2025']:.1f} | {x['tuc_2046']:.1f} |" for x in v["branches"]]
    L.append("")
(OUT / "z205_reference_branches.md").write_text("\n".join(L)); print("\n".join(L))
