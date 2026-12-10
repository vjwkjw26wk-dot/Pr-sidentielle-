"""Z2-06 (chantier Z2) — le facteur commun des parts importées φ atteint-il la borne de la recherche par dichotomie
(M8.simuler : lo, hi = 0,3, 3,0) ? Si oui, les importations de Leontief (qui déterminent la production et le PIB) sont
inférieures à la cible de l'équation d'importations (qui détermine le solde extérieur publié) : l'identité
PIB = C + I + G + X − M est rompue. Test : référence p13 R2 centrale ; en 2046 (dernière année, M8.dem = demande de 2046),
importations de Leontief à φ = 3 comparées à la cible. Série de φ par année. Sortie : resultats/z206_phi_borne.json"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R / "labo/fiches/Z2"), str(R / "labo/fiches/E")]
import numpy as np
import m23_regimes as G
import z202_canaux_chocs as Z

env = Z.env(); mod = env.mod
r = G.simuler(env, G.regime_central("R2", "centrale")); a = r["trajectoire"]
B = mod.B
x_B, M_B, _, _ = mod._leontief_base(dict(mod.tot))
r2 = G.simuler(env, G.regime_central("R2", "centrale"))   # recharge mod.dem de 2046
_, Mtot, _, _ = mod._leontief(float(a.phi[2046]), np.ones(len(mod.P)))
M_cible = M_B * float(a.m[2046]) / float(mod.macro.m[B])
out = {"phi": {int(t): float(v) for t, v in a.phi.items()}, "premiere_annee_phi_sup_2_99": next((int(t) for t, v in a.phi.items() if v > 2.99), None),
       "M_leontief_2046": float(Mtot), "M_cible_2046": float(M_cible), "ecart_pct_cible": float(100 * (Mtot / M_cible - 1)),
       "ecart_pct_pib": float(100 * (M_cible - Mtot) / (sum(mod.va0) + sum(mod.tx0)) * float(mod.macro.pib[B]) / float(a.pib[2046])),
       "M_sur_PIB_volume": {int(t): float(a.m[t] / a.pib[t]) for t in (2025, 2031, 2036, 2041, 2046)}}
pathlib.Path(__file__).with_name("resultats").joinpath("z206_phi_borne.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: v for k, v in out.items() if k != "phi"}, indent=1)); print({t: round(v, 3) for t, v in out["phi"].items() if t >= 2024})
print("M/PIB observé :", {t: round(float(mod.macro.m[t] / mod.macro.pib[t]), 3) for t in (2000, 2010, 2019, 2022)})
