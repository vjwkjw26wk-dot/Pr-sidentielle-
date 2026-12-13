"""A1 (audit D8) — décomposition comptable du résidu Mélenchon par lecture des trajectoires DÉJÀ calculées (D7, pE3,
rho = 0,20). Aucune simulation : lecture de labo/fiches/D7/resultats/d7_trajectoires.pkl et des comptes de base."""
import pickle, pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(R / "src")]
import numpy as np, pandas as pd
T = pickle.load(open(R / "labo/fiches/D7/resultats/d7_trajectoires.pkl", "rb"))
b, a = T["reference"], T[("melenchon", 0.2)]
pd.set_option("display.width", 250)
AN = [2027, 2028, 2029, 2030, 2033, 2036, 2040, 2046]
P = lambda x, y: 100 * (x / a.pib_nominal - y / b.pib_nominal)      # écart de part du PIB (points)
res = lambda z: 100 * (z.capacite_menages + z.capacite_s11 + z.solde + z.get("capacite_s12_interets", 0.0) - z.solde_exterieur) / z.pib_nominal
cal = lambda z: z.recettes - (z.tva_etc + z.fp_impots_menages + z.is_ + z.cotisations + z.fp_autres_recettes)
calD = lambda z: z.depenses - (z.fp_remunerations_publiques + z.fp_conso_publique_hors_remun + z.prestations + z.interets + z.fp_autres_depenses)
Zn = lambda z: z.supplement_demande_fermeture
out = pd.DataFrame({
    "residu_pE3": res(a) - res(b),
    "Z_volume_%PIBvol": 100 * (a.supplement_demande_fermeture / a.pib - b.supplement_demande_fermeture / b.pib),
    "calage_recettes": P(cal(a), cal(b)),
    "calage_depenses": P(calD(a), calD(b)),
    "dividendes_distribues": P(a.dividendes_distribues, b.dividendes_distribues),
    "fuite_dividendes(0,556)": 0.556 * P(a.dividendes_distribues, b.dividendes_distribues),
    "cotisations_APU": P(a.cotisations, b.cotisations),
    "fuite_D61(-0,173)": -0.173 * P(a.cotisations, b.cotisations),
    "prestations_base_APU": P(a.fp_prestations_base, b.fp_prestations_base),
    "fuite_D62(+0,110)": 0.110 * P(a.fp_prestations_base, b.fp_prestations_base),
    "progressivite_IR(APU seul)": P(a.fp_progressivite_ir, b.fp_progressivite_ir),
    "IS_total": P(a.is_, b.is_), "IS_s11": P(a.is_s11, b.is_s11),
    "ebe_s11": P(a.ebe_s11, b.ebe_s11), "ebe_marchand": P(a.ebe_marchand, b.ebe_marchand),
    "remun_publiques": P(a.fp_remunerations_publiques, b.fp_remunerations_publiques),
    "fbcf_s11": P(a.fbcf_s11, b.fbcf_s11), "fbcf_totale_vol_%": 100 * np.log(a.fbcf / b.fbcf),
    "prix_%": 100 * np.log(a.pc / b.pc), "PIBvol_%": 100 * np.log(a.pib / b.pib),
    "PIBnom_%": 100 * np.log(a.pib_nominal / b.pib_nominal),
    "salaire_%": 100 * np.log(a.salaire / b.salaire), "emploi_k": a.emploi - b.emploi,
}).loc[AN]
print(out.T.round(3).to_string())
out.T.to_csv(pathlib.Path(__file__).parent / "a1_decomposition_pE3.csv")
