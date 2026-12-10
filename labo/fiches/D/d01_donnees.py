"""Chantier D — téléchargement des données ouvertes (Eurostat) du module énergie-industrie (M38).

Tous les fichiers passent par `src/telechargement.telecharger` (cache data/raw, registre et empreintes SHA-256).
Exécution : python3 labo/fiches/D/d01_donnees.py   (idempotent : les fichiers présents ne sont pas retéléchargés)
"""
import pathlib
import sys

R = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / "src"))
from telechargement import telecharger  # noqa: E402

B = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
CX = "https://ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/"

# Produits stratégiques (SH4) pour la concentration des fournisseurs : code -> (libellé, produit CPA A64 de rattachement)
PRODUITS_STRATEGIQUES = {
    "2709": ("Pétrole brut", "CPA_B"), "2711": ("Gaz naturel et GPL", "CPA_B"), "2701": ("Houille", "CPA_B"),
    "2612": ("Minerais d'uranium", "CPA_B"), "2710": ("Produits pétroliers raffinés", "CPA_C19"),
    "2844": ("Éléments radioactifs (uranium enrichi)", "CPA_C20"), "2805": ("Métaux alcalins, terres rares (métal)", "CPA_C20"),
    "2846": ("Composés de terres rares", "CPA_C20"), "2836": ("Carbonates (dont carbonate de lithium)", "CPA_C20"),
    "2825": ("Hydroxydes (dont hydroxyde de lithium)", "CPA_C20"), "2814": ("Ammoniac", "CPA_C20"),
    "3102": ("Engrais azotés", "CPA_C20"), "2941": ("Antibiotiques", "CPA_C21"), "3004": ("Médicaments conditionnés", "CPA_C21"),
    "2504": ("Graphite naturel", "CPA_B"), "8105": ("Cobalt", "CPA_C24"), "8112": ("Gallium, germanium, etc.", "CPA_C24"),
    "7601": ("Aluminium brut", "CPA_C24"), "7403": ("Cuivre affiné", "CPA_C24"), "7202": ("Ferro-alliages", "CPA_C24"),
    "8541": ("Semi-conducteurs, cellules photovoltaïques", "CPA_C26"), "8542": ("Circuits intégrés", "CPA_C26"),
    "8471": ("Ordinateurs", "CPA_C26"), "8507": ("Accumulateurs (batteries)", "CPA_C27"), "8501": ("Moteurs et générateurs électriques", "CPA_C27"),
    "8502": ("Groupes électrogènes", "CPA_C27"),
}

FICHIERS = {
    # comptes physiques des flux d'énergie (PEFA) : offre, emploi, emploi pertinent pour les émissions, par branche NACE et produit
    "eurostat_env_ac_pefasu_FR.json": B + "env_ac_pefasu?format=JSON&geo=FR&unit=TJ&stk_flow=SUP&stk_flow=USE&stk_flow=ER_USE"
                                          "&sinceTimePeriod=2015",
    # comptes d'émissions atmosphériques par branche (CO2, GES en équivalent CO2)
    "eurostat_env_ac_ainah_r2_FR.json": B + "env_ac_ainah_r2?format=JSON&geo=FR&unit=THS_T&airpol=CO2&airpol=GHG&sinceTimePeriod=2015",
    # bilan énergétique détaillé (vecteurs × postes), distinct du fichier du cœur eurostat_nrg_bal_c_FR.json
    "eurostat_nrg_bal_c_FR_detail.json": B + "nrg_bal_c?format=JSON&geo=FR&unit=KTOE" + "".join(
        f"&siec={s}" for s in ("TOTAL", "C0000X0350-0370", "O4000XBIO", "G3000", "E7000", "N900H", "RA000", "H8000", "W6100_6220"))
        + "".join(f"&nrg_bal={b}" for b in ("GIC", "IMP", "EXP", "PPRD", "STK_CHG", "FC_E", "FC_IND_E", "FC_TRA_E", "FC_OTH_HH_E",
                                            "FC_OTH_CP_E", "FC_OTH_AF_E", "FC_NE", "TI_EHG_E", "NRG_E", "DL"))
        + "&sinceTimePeriod=2010",
    # importations par pays partenaire (gaz, pétrole, combustibles solides)
    "eurostat_nrg_ti_gas_FR.json": B + "nrg_ti_gas?format=JSON&geo=FR&unit=MIO_M3&siec=G3000&sinceTimePeriod=2018",
    "eurostat_nrg_ti_oil_FR.json": B + "nrg_ti_oil?format=JSON&geo=FR&siec=O4100_TOT&siec=O4600XBIO&sinceTimePeriod=2018",
    "eurostat_nrg_ti_sff_FR.json": B + "nrg_ti_sff?format=JSON&geo=FR&siec=C0000X0350-0370&sinceTimePeriod=2018",
    # production brute d'électricité par combustible (mix électrique)
    "eurostat_nrg_bal_peh_FR.json": B + "nrg_bal_peh?format=JSON&geo=FR&unit=GWH&nrg_bal=GEP" + "".join(
        f"&siec={s}" for s in ("TOTAL", "C0000X0350-0370", "G3000", "O4000XBIO", "N900H", "RA100", "RA300", "RA410", "RA420", "R5110-5150_W6000RI", "W6100_6220", "RA200"))
        + "&sinceTimePeriod=2010",
    # prix de l'électricité et du gaz (ménages : 204/202 ; non-ménages : 205/203), France, Allemagne, UE
    **{f"eurostat_{t}_FR_DE_EU.json": B + f"{t}?format=JSON&geo=FR&geo=DE&geo=EU27_2020&currency=EUR&sinceTimePeriod=2019-S1"
       + ("&unit=KWH" if t in ("nrg_pc_202", "nrg_pc_203") else "")
       for t in ("nrg_pc_202", "nrg_pc_203", "nrg_pc_204", "nrg_pc_205")},
    # taux d'utilisation des capacités dans l'industrie (enquête trimestrielle de la Commission)
    "eurostat_ei_bsin_q_r2_FR.json": B + "ei_bsin_q_r2?format=JSON&geo=FR&indic=BS-ICU-PC&s_adj=SA&sinceTimePeriod=1990-Q1",
    # FIGARO (tableau entrées-sorties interpays produit × produit) : emplois en France par pays d'origine, 2022 (année de base)
    "eurostat_naio_10_fcp_ip4_FR_2022.json": B + "naio_10_fcp_ip4?format=JSON&c_dest=FR&time=2022",
    # Comext : importations françaises de produits stratégiques par pays partenaire (SH4, valeur)
    "comext_DS-045409_FR_strategiques_2022_2024.json": CX + "DS-045409?format=JSON&reporter=FR&flow=1&indicators=VALUE_IN_EUROS&freq=A"
        + "&time=2022&time=2023&time=2024" + "".join(f"&product={p}" for p in PRODUITS_STRATEGIQUES),
}


def telecharger_tout(force=False):
    out = {}
    for nom, url in FICHIERS.items():
        try:
            out[nom] = telecharger(url, nom, force=force)
            print("ok ", nom, out[nom].stat().st_size)
        except Exception as e:  # noqa: BLE001
            print("ÉCHEC", nom, e)
    return out


if __name__ == "__main__":
    telecharger_tout()
