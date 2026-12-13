"""Reconstruction de u* (pG2) pour les trois programmes : valeurs intermédiaires, unités, coefficients ; comparaison
au u* simulé (emploi structurel / population active). Aucune modification."""
import sys, pathlib, pickle
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC)]
import numpy as np, pandas as pd
import m23_regimes as G, m8_modele as M8, m7_equations as E
tr = pickle.load(open(RAC / "labo/fiches/V8/resultats/traductions_p5.pkl", "rb"))
env = G.Environnement.charger("pG2", "part_constante")
with G.configuration_active(env):
    beta = env.mod.beta_ws(); lam = None
    asym = M8._par(env.R["exogenes"], "ASYM_SALAIRES"); asym_on = M8.SPEC.get("ustar_asymetrie", True)
    phil = E.PHILLIPS
print(f"Pente de Phillips γ = {phil:.4f} ; β = γ/λ = {beta:.4f} par point de chômage ; ASYM_SALAIRES = {asym} (actif : {asym_on}) ;"
      f" β effectif = {beta * (asym if asym_on else 1):.4f} ; Σ (SIGMA_W) = {M8.SIGMA_W}")
T = pickle.load(open(RAC / "labo/fiches/D8/resultats/d8_traj_pG2.pkl", "rb")); b = T[("pG2", "reference")]
def us(x):
    pa = x.emploi / (1 - x.chomage / 100); return 100 * (1 - x.emploi_structurel / pa)
rows = []
for p in ("melenchon", "le_pen", "philippe"):
    ec = tr[p][0]["ecarts"]; niv = (ec.get("niveaux", (None, {}))[1] or {})
    coin = float(niv["coin_socio_fiscal"].get(2046, 0.0)) if "coin_socio_fiscal" in niv else 0.0
    smic = float(niv["smic_ws"].get(2046, 0.0)) if "smic_ws" in niv else 0.0
    cs = ec.get("chomage_structurel", (None, pd.Series(dtype=float)))[1]
    du_base = float(cs.get(2046, 0.0)) if isinstance(cs, pd.Series) else 0.0
    b_eff = beta * (asym if asym_on else 1)
    dec = (M8.SIGMA_W * coin + smic) / b_eff
    a = T[("pG2", p)]
    rows.append({"programme": p, "coin_log": coin, "smic_relatif_log": smic, "Σ·coin + smic": M8.SIGMA_W * coin + smic,
                 "beta_eff": b_eff, "decalage_WS_pt": dec, "u_base_traduction_pt": du_base,
                 "u*_reconstruit_pt": dec + du_base, "u*_simule_2046_pt": float(us(a)[2046] - us(b)[2046]),
                 "u*_si_beta_0044_pt": (M8.SIGMA_W * coin + smic) / (0.044 * (asym if asym_on else 1)) + du_base})
D = pd.DataFrame(rows); D.to_csv(pathlib.Path(__file__).parent / "resultats" / "a203_ustar.csv", index=False)
print(D.round(4).T.to_string())
