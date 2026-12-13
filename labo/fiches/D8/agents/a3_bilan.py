"""A3 (audit D8) — flux à un seul côté des programmes Le Pen et Philippe, comparés au résidu observé pE8 (R2).
AUCUNE SIMULATION : lecture des trajectoires pE8 déjà calculées (labo/fiches/D8/resultats/d8_traj_pE8.pkl), des
traductions en cache (/tmp/trads.pkl) et des comptes de base (Eurostat via m8_modele.comptes_menages_apu, compte des
sociétés M21.donnees : lecture de données)."""
import pickle, pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd
import m7_series as S
import m8_modele as M8
import m21_societes as M21

m = S.macro()
B = 2022
PIB25, PIB24 = float(m.pib_cp[2025]), float(m.pib_cp[2024])
men, apu = M8.comptes_menages_apu()
mb, ab = men.loc[B], apu.loc[B]
sb = M21.donnees().loc[B]
T = pickle.load(open(R / "labo/fiches/D8/resultats/d8_traj_pE8.pkl", "rb"))
TR = pickle.load(open("/tmp/trads.pkl", "rb"))
ref = T[("pE8", "reference")]
AN = [2027, 2028, 2030, 2033, 2036, 2040, 2046]

# coefficients de base (B = 2022)
K_D61 = float(mb.d61 / ab.d61rec) - 1                       # ménages paient 519, APU reçoivent 442
K_D62 = float(mb.d62 / ab.d62pay) - 1                       # ménages reçoivent 566, APU versent 510
K_DIV = float((sb.men_d42_recus + sb.s2_d42_recus - sb.div_nets) / sb.div_final)   # 0,476 + 0,469 − 0,389
R_H = float(mb.d5 / (mb.d1 + mb.ebe + mb.d4 + mb.d62))     # taux d'impôt des ménages sur leur base
INT0 = float(ab.d41pay / m.pib_cp[B])
PART_D2 = float(ab.d2rec / m.pib_cp[B]); PART_C = float(m.c_cp[B] / m.pib_cp[B])


def residu(a):
    return 100 * (a.capacite_menages + a.capacite_s11 + a.solde + a.capacite_s12_interets - a.solde_exterieur) / a.pib_nominal


def part(a, col):
    return a[col] / a.pib_nominal


def D(a, col):                                               # écart de part du PIB (points), variante − référence
    return 100 * (part(a, col) - part(ref, col))


def generiques(a):
    """Postes génériques (mêmes mécanismes pour tout programme), en points de PIB."""
    g = {}
    g["G1 dividendes (S11 ne paie que kappa)"] = K_DIV * D(a, "dividendes_distribues")
    g["G2 D61 (519 payés / 442 reçus)"] = -K_D61 * D(a, "cotisations")
    g["G3 D62 (566 reçus / 510 versés)"] = K_D62 * D(a, "fp_prestations_base")
    # D5 : les ménages paient l'impôt sur ajust_prestations, prestations des mesures et ARE ; pas les APU ; progressivité
    # de l'IR côté APU seulement
    ext_a = (a.prestations - a.fp_prestations_base) / a.pib_nominal
    ext_b = (ref.prestations - ref.fp_prestations_base) / ref.pib_nominal
    g["G4 D5 (impôt sur prestations hors base ; progressivité IR)"] = -R_H * 100 * (ext_a - ext_b) + D(a, "fp_progressivite_ir")
    # EBE de S11 = EBE_B/EBE_marchand_B x EBE marchand : la part (1 − rho) d'une variation n'est attribuée à personne
    rho = float((ref.ebe_s11 / ref.ebe_marchand).loc[2030])
    g["G5 EBE marchand hors S11 (1 - %.3f)" % rho] = -(1 - rho) * D(a, "ebe_marchand")
    # intérêts : ménages reçoivent 0,17 x écart de l'année précédente, APU paient l'écart de l'année
    def lag(x):
        d41e = x.interets - INT0 * x.pib_nominal
        return 100 * 0.17 * (d41e.shift(1) - d41e) / x.pib_nominal
    g["G6 intérêts aux ménages (décalage d'un an)"] = lag(a) - lag(ref)
    return g


def le_pen(a, tr):
    o = {}
    cal = tr["ecarts"]["calage"][1]["recettes"]
    o["P04 contribution UE (recette APU sans contrepartie extérieure)"] = pd.Series({t: float(cal.get(t, 0.0)) for t in a.index})
    niv = tr["ecarts"]["niveaux"][1]
    n_d2 = pd.Series({t: float(niv["impots_produits"].get(t, 0.0)) for t in a.index})
    n_pc = pd.Series({t: float(niv["prix_conso"].get(t, 0.0)) for t in a.index})
    c_nom = a.rdb - a.epargne_menages
    n_eff = a.impose_effort_impots_produits.fillna(0.0) / 100 / PART_D2           # niveau additif de l'instrument R2
    brut = a.tva_etc / (1 + n_d2 + n_eff)
    perte_apu = brut * n_d2                                                      # direct (−10 Md€ de 2025, indexé)
    perte_apu2 = brut * 0.41 * (np.exp(n_pc) - 1)                                # d2 assis sur la conso. au prix d'acquisition
    gain_men = c_nom * (np.exp(-n_pc) - 1)                                       # coin fiscal du prix à la consommation
    prof = pd.Series({t: (5000.0 * a.pib_nominal[t] / PIB24 if t >= 2027 else 0.0) for t in a.index})   # mesure_profits S11
    o["P10 TVA énergie (APU −10 ; ménages coin ; S11 +5)"] = 100 * (perte_apu + perte_apu2 + gain_men + prof) / a.pib_nominal
    return o


def philippe(a, tr):
    o = {}
    cal = tr["ecarts"]["calage"][1]["recettes"]
    exo = tr["comportements"]["temps_travail_v11"]["exoneration_cotisations_M€"]
    s_exo = pd.Series({t: (-100 * exo / PIB25 if t >= 2027 else 0.0) for t in a.index})
    o["H06 exonération des heures sup. (APU −16,8 ; ménages paient toujours D61)"] = s_exo
    reste = pd.Series({t: float(cal.get(t, 0.0)) for t in a.index}) - s_exo   # impôts de production : −25 + IS 1,875
    prof = pd.Series({t: (100 * 7500.0 / PIB24 if t >= 2028 else 0.0) for t in a.index})
    o["H11a impôts de production (APU −25 + IS 1,9 ; S11 +7,5)"] = reste + prof
    return o


lignes = {}
for p, f in (("le_pen", le_pen), ("philippe", philippe)):
    a = T[("pE8", p)]
    tr, _ = TR[p]
    tab = {**f(a, tr), **generiques(a)}
    tab = pd.DataFrame({k: pd.Series(v).reindex(AN) for k, v in tab.items()}).T
    tab.loc["somme identifiée"] = tab.sum()
    tab.loc["résidu observé pE8"] = (residu(a) - residu(ref)).reindex(AN)
    tab.loc["non expliqué"] = tab.loc["résidu observé pE8"] - tab.loc["somme identifiée"]
    print("=====", p)
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 80)
    print(tab.round(3).to_string())
    tab.insert(0, "programme", p)
    lignes[p] = tab
out = pd.concat(lignes.values())
out.round(4).to_csv(pathlib.Path(__file__).parent / "a3_bilan_le_pen_philippe.csv")
print("coefficients : K_D61 %.4f K_D62 %.4f K_DIV %.4f R_H %.4f INT0 %.4f" % (K_D61, K_D62, K_DIV, R_H, INT0))
