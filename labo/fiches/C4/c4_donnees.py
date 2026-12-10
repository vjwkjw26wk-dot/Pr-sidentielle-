"""C4 — téléchargement des données ouvertes : patrimoine des ménages (Eurostat, comptes de patrimoine transmis par
l'Insee), prix des logements, revenu disponible et consommation des ménages. Registre : src/telechargement.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "src"))
from telechargement import eurostat

FICHIERS = {
    # actifs et passifs financiers des ménages et ISBLSM (S14_S15), consolidés ou non : non consolidés (NCO)
    "fin": ("nasa_10_f_bs", {"geo": "FR", "sector": "S14_S15", "co_nco": "NCO", "unit": "MIO_EUR",
                             "na_item": ["F", "F2", "F3", "F4", "F5", "F6", "BF90"], "finpos": ["ASS", "LIAB"]},
            "eurostat_nasa_10_f_bs_S14S15_FR.json"),
    # actifs non financiers (logements, terrains) des ménages : comptes de patrimoine
    "nfa": ("nama_10_nfa_bs", {"geo": "FR", "sector": "S14_S15", "unit": "CP_MEUR",
                               "asset10": ["N1N", "N11N", "N111N", "N2N", "N211N"]},
            "eurostat_nama_10_nfa_bs_S14S15_FR.json"),
    # prix des logements (indice annuel, 2015 = 100)
    "hpi": ("prc_hpi_a", {"geo": "FR", "unit": "I15_A_AVG", "purchase": ["TOTAL", "DW_EXST"]}, "eurostat_prc_hpi_a_FR.json"),
    # revenu disponible brut, consommation finale des ménages (S14_S15), courants
    "nf": ("nasa_10_nf_tr", {"geo": "FR", "sector": "S14_S15", "unit": "CP_MEUR", "direct": ["PAID", "RECV"],
                             "na_item": ["B6G", "P3", "B8G", "D41", "D4"]}, "eurostat_nasa_10_nf_tr_S14S15_FR.json"),
}

if __name__ == "__main__":
    for k, (code, f, nom) in FICHIERS.items():
        try:
            d = eurostat(code, f, nom)
            print(k, len(d), sorted({kk[-1] for kk in d})[:3], "…", sorted({kk[-1] for kk in d})[-2:])
        except Exception as e:  # noqa: BLE001
            print(k, "ECHEC", e)
