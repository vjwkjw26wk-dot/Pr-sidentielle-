"""A1 (audit D8) — bilan des flux à un seul côté du programme Mélenchon, comparé au résidu observé (pE6, D7).
Aucune simulation : lecture des trajectoires D7 (pE3, rho 0,20), du résidu pE6 publié (d7_comptes_pE6.csv), de la
traduction en cache (labo/fiches/V8/resultats/traductions_p5.pkl) et des comptes de base (Eurostat, TES)."""
import pickle, pathlib, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[4]
sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np, pandas as pd
import m7_series as S
m = S.macro()
PIB25, PIB24 = float(m.pib_cp[2025]), float(m.pib_cp[2024])
T = pickle.load(open(R / "labo/fiches/D7/resultats/d7_trajectoires.pkl", "rb"))
b, a = T["reference"], T[("melenchon", 0.2)]
d = pd.read_csv(R / "labo/fiches/D7/resultats/d7_comptes_pE6.csv")
x = d[d.regime == "R2"].pivot_table(index="annee", columns="cas", values="residu")
obs = (x["melenchon"] - x["reference"])
tr, _ = pickle.load(open(R / "labo/fiches/V8/resultats/traductions_p5.pkl", "rb"))["melenchon"]
com = tr["comportements"]
AN = [2027, 2028, 2029, 2030, 2033, 2036, 2040, 2046]
sh = lambda md_t: {t: 100 * md_t.get(t, 0.0) / PIB25 for t in AN}          # Md€ 2025 -> points (part constante)
# 1. prélèvements sur le patrimoine (APU seul) : recettes ciblées patrimoine/finance/fraude + successions
prel = {}
for r_ in com["recettes_ciblees"]:
    if r_["assiette"] in ("patrimoine", "finance", "fraude"):
        for t, v in r_["net_M€"].items():
            prel[int(t)] = prel.get(int(t), 0.0) + v
for t in range(2027, 2048):
    prel[t] = prel.get(t, 0.0) + com["successions"]["net_centrale_M€"] * (0.5 if t == 2027 else 1.0)
# 2. investissement hors APU (demande sans payeur) : volume additionnel x (1,01)^(t-2025) (indice multiplicatif
#    appliqué à une référence qui croît de 1 %/an), valorisé au déflateur du PIB de la variante (approximation du prix
#    de l'investissement)
defl = a.pib_nominal / a.pib
ha = tr["hors_apu"]["hors_apu_additionnel_Md€_2025"]
hors_apu = {t: 100 * ha.get(t, 0.0) * 1e3 * 1.01 ** (t - 2025) * float(defl[t] / defl[2025]) / float(a.pib_nominal[t]) for t in AN}
hors_apu_route = {t: 100 * ha.get(t, 0.0) * 1e3 * float(defl[t] / defl[2025]) / float(a.pib_nominal[t]) for t in AN}
# 3. coût public du SMIC (recette APU négative, sans bénéficiaire) : 15,03 x 660 M€
smic = sh({t: -15.0257 * 660.0 for t in AN})
# 4. taux_is : supplément d'IS retiré une seconde fois des profits (mm["profits"]) ; part taux_is de mm["profits"]
p_is = float(-tr["mesure_menages"]["profits"]) - 13940.0 - 3000.0 * 0.3
is_dc = {t: -100 * p_is / PIB24 for t in AN}
# 5. impôts de production : part répercutée (prix 0,5 + salaires 0,2) non retirée de S11
ip = sh({t: 3000.0 * 0.7 - 3000.0 * 0.3 * 0.25 for t in AN})
# 6. fuites génériques (coefficients de base 2022)
P = lambda u, v: 100 * (u / a.pib_nominal - v / b.pib_nominal)
div = 0.556 * P(a.dividendes_distribues, b.dividendes_distribues)
d61 = -0.174 * P(a.cotisations, b.cotisations)
d62 = 0.110 * P(a.fp_prestations_base, b.fp_prestations_base)
prog = P(a.fp_progressivite_ir, b.fp_progressivite_ir)
# 7. fermeture attribuée à la consommation (pE6) : ménages au prix d'acquisition, production au prix de base, impôts
#    sur les produits de c_z non perçus par les APU : (c_cp/C_TES_base - 1) = 0,128 (2022)
defB = float(m.pib_cp[2022] / m.pib[2022])
zt = {t: -0.128 * 100 * float((a.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / a.pib[t]) / defB for t in AN}
# 2b. terme croisé : l'indice multiplicatif de L33 s'applique à une série déjà majorée par L32 (1 + 0,0764) :
#     demande hors APU supplémentaire = 7,64 % de la demande hors APU, sans payeur ni routage
E = tr["ecarts"]
f32 = float(E["autres_investissements"][1].get(2027, 1.0)) - 1.0
croise = {t: hors_apu[t] * f32 for t in AN}
# 8. L34 (retour à 62 ans) : emploi_additionnel < 0 retiré de la masse salariale des ménages (_idx_masse) sans
#    contrepartie chez les employeurs (le coût salarial des branches porte sur n_br, hors emploi_additionnel).
#    Rémunération marchande par tête (2022) = (1 - sp) x D1 ménages / emploi marchand = 1 004 Md€ / 20 881 milliers.
ea = E["emploi_additionnel"][1]
w22 = float(b.salaire[2023]) / 1.04
l34 = {t: 100 * float(ea.get(t, 0.0)) * (1004e3 / 20881) * float(a.salaire[t]) / w22 / float(a.pib_nominal[t]) for t in AN}
tab = pd.DataFrame({"1_prelevements_patrimoine": sh(prel), "2_hors_apu": hors_apu, "2b_hors_apu_terme_croise_L32": croise, "3_smic_cout_public": smic,
                    "4_taux_is_double_compte": is_dc, "5_impots_production": ip,
                    "6a_dividendes": div.loc[AN], "6b_D61": d61.loc[AN], "6c_D62": d62.loc[AN], "6d_progressivite_IR": prog.loc[AN],
                    "7_TVA_fermeture_Z": zt, "8_L34_emploi_additionnel": l34}).T
tab.loc["somme_identifiee"] = tab.sum()
tab.loc["residu_observe_pE6"] = obs.loc[AN]
tab.loc["non_explique"] = tab.loc["residu_observe_pE6"] - tab.loc["somme_identifiee"]
tab.loc["apres_D8_attendu (=obs - 1 - 2route)"] = obs.loc[AN] - pd.Series(sh(prel)) - pd.Series(hors_apu_route)
tab.loc["dont_hors_apu_non_route_apres_D8"] = pd.Series(hors_apu) + pd.Series(croise) - pd.Series(hors_apu_route)
pd.set_option("display.width", 250)
print(tab.round(3).to_string())
tab.round(4).to_csv(pathlib.Path(__file__).parent / "a1_bilan_melenchon.csv")
print("part taux_is de mm['profits'] (M€ 2024) :", round(p_is), " ; deflateur 2022 :", round(defB, 4))
