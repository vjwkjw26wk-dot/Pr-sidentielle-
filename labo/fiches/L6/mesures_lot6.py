"""Lot 6 — catalogue des mesures élémentaires évaluées une à une (curseurs du simulateur, amplitude standard de l'ordre
de 0,1 à 0,4 point de PIB, ou amplitude usuelle du débat public pour les mesures non budgétaires). Les valeurs sont celles
des curseurs (absolues pour ir_t4, taux_is, temps_travail, age_legal)."""
MESURES = {
    "M01_education_+10Md": ("education", 10.0),
    "M02_sante_+10Md": ("sante", 10.0),
    "M03_invest_public_+10Md": ("investissement_public", 10.0),
    "M04_aide_RD_+3Md": ("recherche", 3.0),
    "M05_formation_+2Md": ("formation", 2.0),
    "M06_emploi_public_+100k": ("emploi_public", 100.0),
    "M07_point_indice_+3%": ("point_indice", 3.0),
    "M08_cotis_employeurs_-10Md": ("cotisations_employeurs", -10.0),
    "M09_impots_production_-10Md": ("impots_production", -10.0),
    "M10_IS_-3pts": ("taux_is", 22.8),
    "M11_TVA_-1pt": ("tva", -1.0),
    "M12_CSG_activite_-1pt": ("csg_activite", -1.0),
    "M13_IR_tranche_sup_+5pts": ("ir_t4", 50.0),
    "M14_RSA_+10%": ("rsa", 10.0),
    "M15_prime_activite_+10%": ("prime_activite", 10.0),
    "M16_transferts_+0,3ptPIB": ("transferts_menages", 0.3),
    "M17_SMIC_+5%": ("smic", 5.0),
    "M18_age_legal_65": ("age_legal", 65),
    "M19_ISF_0,5%": ("isf", 0.5),
    "M20_successions_+30%": ("successions", 30.0),
    "M21_37_heures": ("temps_travail", 37.0),
    "M22_chomage_-10%": ("assurance_chomage", -10.0),
    "M23_fonctionnement_-10Md": ("autres_depenses", -10.0),
}
