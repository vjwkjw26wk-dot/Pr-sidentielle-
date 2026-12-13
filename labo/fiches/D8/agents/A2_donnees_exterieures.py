"""A2 (D8) — Comptes extérieurs observés 2015-2025 : PEN ventilée, rendements apparents, revenus, valorisation.
Lecture seule des fichiers bruts Eurostat (data/raw, téléchargés par src/telechargement.py) ; aucune simulation.
Usage : python3 -I labo/fiches/D8/agents/A2_donnees_exterieures.py"""
import sys, json, pathlib
RAC = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(RAC / "src"))
from telechargement import jsonstat_dict  # noqa: E402
import pandas as pd  # noqa: E402
RAW = RAC / "data" / "raw"
OUT = pathlib.Path(__file__).parent
pd.set_option("display.width", 250)


def tableau(nom):
    d = json.loads((RAW / nom).read_text())
    dims = [i for i, t in zip(d["id"], d["size"]) if t > 1]
    s = pd.Series(jsonstat_dict(d))
    s.index = s.index.set_names(dims) if isinstance(s.index, pd.MultiIndex) else s.index.rename(dims[0])
    return s / 1000.0  # Md€


iip = tableau("eurostat_bop_iip6_A_FR_S1_2012.json").unstack("time")
iip13 = tableau("eurostat_bop_iip6_A_FR_S13_2012.json").unstack("time")
c6 = tableau("eurostat_bop_c6_A_FR_S1_2012.json").unstack("time")
c613 = tableau("eurostat_bop_c6_A_FR_S13_2012.json").unstack("time")
gdp = tableau("eurostat_nama_10_gdp_B1GQ_FR_2012.json")
gov = tableau("eurostat_gov_10dd_edpt1_GD_D41_FR_2012.json").unstack("time")
for t in (iip, iip13, c6, c613, gov):
    t.columns = t.columns.astype(int)
gdp.index = gdp.index.astype(int)
Y = gdp
AN = list(range(2015, 2026))
I = lambda item, sf: iip.loc[(item, sf)]
C = lambda item, sf: c6.loc[(item, sf)]

# 1. PEN et positions brutes (% PIB)
p = pd.DataFrame({
    "PEN": I("FA", "N_LE"), "ID": I("FA__D__F", "N_LE"), "PF_actions": I("FA__P__F5", "N_LE"),
    "PF_dette": I("FA__P__F3", "N_LE"), "derives": I("FA__F__F7", "N_LE"), "autres_inv": I("FA__O__F", "N_LE"),
    "reserves_residu": I("FA", "N_LE") - I("FA__D__F", "N_LE") - I("FA__P__F", "N_LE") - I("FA__F__F7", "N_LE") - I("FA__O__F", "N_LE"),
    "actifs_bruts": I("FA", "A_LE"), "passifs_bruts": I("FA", "L_LE"),
    "actifs_hors_derives": I("FA", "A_LE") - I("FA__F__F7", "A_LE"),
    "passifs_hors_derives": I("FA", "L_LE") - I("FA__F__F7", "L_LE")}).T
pp = 100 * p / Y
# 2. dette publique détenue à l'étranger
dext = (iip13.loc[("FA__P__F3", "L_LE")] + iip13.loc[("FA__O__F", "L_LE")])
dette = gov.loc["GD"]; d41 = gov.loc["D41PAY"]
pub = pd.DataFrame({"passifs_ext_APU_Md": dext, "passifs_ext_APU_pib": 100 * dext / Y,
                    "dette_maastricht_pib": 100 * dette / Y, "part_non_res_valeur_marche": 100 * dext / dette,
                    "interets_verses_rdm_APU_Md": c613.loc[("D4P__F", "DEB")], "D41_APU_Md": d41,
                    "part_interets_rdm": 100 * c613.loc[("D4P__F", "DEB")] / d41,
                    "taux_app_dette_ext_APU": 100 * c613.loc[("D4P__F", "DEB")] / ((dext + dext.shift(1)) / 2),
                    "taux_app_dette_APU": 100 * d41 / ((dette + dette.shift(1)) / 2)}).T
# 3. revenus d'investissements et rendements apparents (encours moyen début/fin d'année)
moy = lambda s: (s + s.shift(1, axis=0)) / 2 if isinstance(s, pd.Series) else None
def rend(flux, stock):
    st = stock.copy(); m = (st + st.shift(1)) / 2
    return 100 * flux / m
r = pd.DataFrame({
    "r_actifs": rend(C("D4P__F", "CRE"), p.loc["actifs_hors_derives"]),
    "r_passifs": rend(C("D4P__F", "DEB"), p.loc["passifs_hors_derives"]),
    "r_ID_actifs": rend(C("D4P__D__F", "CRE"), I("FA__D__F", "A_LE")),
    "r_ID_passifs": rend(C("D4P__D__F", "DEB"), I("FA__D__F", "L_LE")),
    "r_PFact_actifs": rend(C("D4S__P__F5", "CRE"), I("FA__P__F5", "A_LE")),
    "r_PFact_passifs": rend(C("D4S__P__F5", "DEB"), I("FA__P__F5", "L_LE")),
    "r_PFdet_actifs": rend(C("D41__P__F3", "CRE"), I("FA__P__F3", "A_LE")),
    "r_PFdet_passifs": rend(C("D41__P__F3", "DEB"), I("FA__P__F3", "L_LE")),
    "r_AI_actifs": rend(C("D4P__O__F", "CRE"), I("FA__O__F", "A_LE")),
    "r_AI_passifs": rend(C("D4P__O__F", "DEB"), I("FA__O__F", "L_LE")),
    "r_reserves": rend(C("D4P__F", "CRE") - C("D4P__D__F", "CRE") - C("D4P__P__F", "CRE") - C("D4P__O__F", "CRE"), I("FA", "N_LE") - I("FA__D__F", "N_LE") - I("FA__P__F", "N_LE") - I("FA__F__F7", "N_LE") - I("FA__O__F", "N_LE")),
    "r_passifs_prives": rend(C("D4P__F", "DEB") - c613.loc[("D4P__F", "DEB")], p.loc["passifs_hors_derives"] - dext),
}).T
r.loc["ecart_actifs_passifs"] = r.loc["r_actifs"] - r.loc["r_passifs"]
r.loc["ecart_actifs_passifs_prives"] = r.loc["r_actifs"] - r.loc["r_passifs_prives"]
# 4. comptes courants (% PIB)
cc = pd.DataFrame({"solde_courant": C("CA", "BAL"), "biens_services": C("GS", "BAL"),
                   "revenus_primaires": C("IN1", "BAL"), "remunerations_D1": C("D1", "BAL"),
                   "revenus_investissement": C("D4P__F", "BAL"), "dont_ID": C("D4P__D__F", "BAL"),
                   "dont_PF": C("D4P__P__F", "BAL"), "dont_AI": C("D4P__O__F", "BAL"), "dont_reserves": C("D4P__F", "BAL") - C("D4P__D__F", "BAL") - C("D4P__P__F", "BAL") - C("D4P__O__F", "BAL"),
                   "autres_rev_prim_residu": C("IN1", "BAL") - C("D1", "BAL") - C("D4P__F", "BAL"),
                   "revenus_secondaires": C("IN2", "BAL"), "compte_capital": C("KA", "BAL"),
                   "compte_financier": C("FA", "NET"), "erreurs_omissions": C("EO", "NET")}).T
ccp = 100 * cc / Y
# 5. réconciliation flux-stocks (Md€)
dN = p.loc["PEN"].diff()
v = pd.DataFrame({"dPEN": dN, "CA_plus_KA": C("CA", "BAL") + C("KA", "BAL"), "FA_net": C("FA", "NET"),
                  "change_K7A": I("FA", "A_K7A") - I("FA", "L_K7A"), "prix_K7B": I("FA", "A_K7B") - I("FA", "L_K7B"),
                  "autres_vol_KA": I("FA", "A_KA") - I("FA", "L_KA")}).T
v.loc["ecart_dPEN_moins_CA_KA"] = v.loc["dPEN"] - v.loc["CA_plus_KA"]
v.loc["controle_FA+K7+KA-dPEN"] = v.loc["FA_net"] + v.loc["change_K7A"] + v.loc["prix_K7B"] + v.loc["autres_vol_KA"] - v.loc["dPEN"]
vp = 100 * v / Y

if __name__ == "__main__":
    for nom, t, nd in [("PEN et positions (% PIB)", pp, 1), ("Dette publique détenue à l'étranger", pub, 1),
                       ("Rendements apparents (%)", r, 2), ("Compte courant (% PIB)", ccp, 2),
                       ("Réconciliation flux-stocks (Md€)", v, 0), ("Réconciliation flux-stocks (% PIB)", vp, 1)]:
        print("\n==", nom); print(t[AN].round(nd).to_string())
    s = v[list(range(2016, 2026))].sum(axis=1)
    print("\nCumul 2016-2025 (Md€):"); print(s.round(0).to_string())
    print("Moyennes 2015-2025 rendements:"); print(r[AN].mean(axis=1).round(2).to_string())
    print("Moyennes 2023-2025 rendements:"); print(r[[2023, 2024, 2025]].mean(axis=1).round(2).to_string())
    pd.concat({"positions_pct_pib": pp[AN], "dette_publique_ext": pub[AN], "rendements_pct": r[AN],
               "courant_pct_pib": ccp[AN], "reconciliation_Md": v[AN]}).to_csv(OUT / "A2_donnees_2015_2025.csv")
