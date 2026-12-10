"""C3 — Sensibilité de la référence pC3 à l'amortissement des tendances (pénétration des importations, parts de marché)
et aux élasticités du commerce : demi-vie 5, 20 ans, sans amortissement (extrapolation linéaire). Chaque variante est
une référence recalibrée (clé de cache distincte : clé fictive « c3_variante » ajoutée à SPEC dans ce seul processus).
Usage : python3 labo/fiches/C3/c3_sensibilite.py [noms de variantes]"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from c3_reference import *  # noqa
import m40_commerce as C3

VARIANTES = {"demi_vie_5": {"demi_vie_tendance": 5.0}, "demi_vie_20": {"demi_vie_tendance": 20.0},
             "lineaire": {"demi_vie_tendance": None}}


def main():
    noms = sys.argv[1:] or list(VARIANTES)
    orig = G.CONFIGURATIONS["pC3"]
    defaut = dict(C3.PARAMS)
    lignes = []
    for nom in noms:
        C3.PARAMS.clear(); C3.PARAMS.update(defaut); C3.PARAMS.update(VARIANTES[nom])
        G.CONFIGURATIONS["pC3"] = lambda: (orig(), M8.SPEC.update({"c3_variante": nom}))
        try:
            env = G.Environnement.charger("pC3", "part_constante")
            b, d = tableau(env, "R0")
        finally:
            G.CONFIGURATIONS["pC3"] = orig
            C3.PARAMS.clear(); C3.PARAMS.update(defaut)
        for t in (2036, 2046):
            lignes.append({"variante": nom, "annee": t, **d.loc[t].to_dict()})
        df = pd.DataFrame(lignes)
        (RES / "c3_sensibilite.md").write_text("# C3 — Sensibilité de la référence pC3 (R0) à l'amortissement des tendances\n\n"
                                               + df.set_index(["variante", "annee"]).round(3).to_markdown() + "\n")
        print(df.round(3).to_string())


if __name__ == "__main__":
    main()
