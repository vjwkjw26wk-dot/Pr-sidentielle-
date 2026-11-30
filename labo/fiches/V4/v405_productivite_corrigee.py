"""V4-05 — Correction des sensibilités à la productivité (v402, v602).

Défaut constaté : les traductions de programmes fixent `productivite` en mode « valeur » (série complète, calculée sur
l'environnement central). Appliquées APRÈS la variante d'environnement (m23.simuler), elles effaçaient le choc de
productivité dans le monde « programme » mais pas dans la référence : l'écart mesuré mélangeait l'effet du programme et
celui de ±0,5 point de productivité. Le Pen (sans écart de productivité) n'était pas touché.

Correction : le choc de productivité est appliqué après le programme, dans les deux mondes (référence : programme nul).
Les autres variantes (configurations, taux, inflation importée, transmission) ne sont pas concernées.

Usage : python3 labo/fiches/V4/v405_productivite_corrigee.py [programmes] [combinaisons]
Sortie : labo/fiches/V4/resultats/v405_productivite.csv
"""
import pathlib, pickle, sys, time
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R / "tests"), str(R / "labo/fiches/V4"), str(R / "labo/fiches/V3"), str(R / "labo/fiches/V6")]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P
from v402_sensibilites import indic, prod

OUT = R / "labo/fiches/V4/resultats"; F = OUT / "v405_productivite.csv"
T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:7.0f} s]", *a, flush=True)


def avec_choc(trad, dx, nom):
    f = prod(dx)
    def app(mod, ex):
        if trad is not None:
            P.appliquer_ecarts(trad, ex)
        f(mod, ex)
    return G.Programme(nom, app, nom)


def evaluer(env, reg, trad, dx, refs):
    if dx not in refs:
        refs[dx] = G.simuler(env, reg, avec_choc(None, dx, f"ref{dx}"))
    ref = refs[dx]
    return G.simuler(env, reg, avec_choc(trad, dx, f"prog{dx}"), effort_impose=ref["effort"], ref_traj=ref["trajectoire"])["trajectoire"], ref["trajectoire"]


def main(quoi):
    rows = pd.read_csv(F).to_dict("records") if F.exists() else []
    env = G.Environnement.charger("p5", "part_constante"); reg = G.regime("R2")
    refs = {}
    cas = []
    if "programmes" in quoi:
        t = pickle.load(open(OUT / "traductions_p5.pkl", "rb"))
        cas += [("programme", c, v[0]) for c, v in t.items()]
    if "combinaisons" in quoi:
        import v602_combinaisons as C6
        env_h = G.Environnement.charger("p5", "historique")
        for n in ("C1", "C2", "C3", "C3b"):
            trad, _, _ = C6.traduire(C6.definir()[n]["curseurs"], env_h, n)
            cas.append(("combinaison", n, trad))
    rows = [r for r in rows if (r["type"], r["nom"]) not in {(a, b) for a, b, _ in cas}]
    for typ, nom, trad in cas:
        for lib, dx in (("central", 0.0), ("productivité +0,5", 0.005), ("productivité −0,5", -0.005)):
            a, b = evaluer(env, reg, trad, dx, refs)
            for an in (2031, 2036):
                rows.append({"type": typ, "nom": nom, "variante": lib, "annee": an, **indic(a, b, an)})
            log(typ, nom, lib, "dette 2036", round(float(a.dette_pib[2036] - b.dette_pib[2036]), 2), "PIB", round(float(100 * np.log(a.pib[2036] / b.pib[2036])), 2))
        pd.DataFrame(rows).to_csv(F, index=False)


if __name__ == "__main__":
    main(sys.argv[1:] or ["programmes"])
