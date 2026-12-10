"""Chantier P — sensibilité de la croissance des pensions de M9 à la trajectoire des salaires (M8 p10 contre salaire
réel +0,7 %/an à partir de 2026, hypothèse de productivité du COR 2026 [H]), prix de p10. Écrit
resultats/p_sensibilite_salaires.md."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from p_commun import *  # noqa: F401,F403
from p_decomposition import VARIANTES  # noqa: E402


def main():
    env = environnement_p10()
    act = M9.ActiviteSeniors()
    L = ["# Chantier P — sensibilité aux salaires (M9 isolé, prix p10)", "",
         "| Variante | Salaires | N 25-30 | PM 25-30 | M 25-30 | PM 30-45 | M 30-45 | M 25-36 |", "|---|---|---|---|---|---|---|---|"]
    cum = {}
    for code, lib, o in VARIANTES:
        cum = {**cum, **o}
        if code not in ("V0", "V6", "V7"):
            continue
        with options(**cum):
            P = M9.Pensions(act)
            prix, sal = trajectoires(env, P)
            sal_cor = dict(sal)
            for t in range(2026, 2048):
                sal_cor[t] = sal_cor[t - 1] * (prix[t] / prix[t - 1]) * 1.007
            for nom, sw in (("M8 p10", sal), ("réel +0,7 %/an", sal_cor)):
                s = serie(P, prix, sw, range(2025, 2046))
                L.append(f"| {code} {lib} | {nom} | {taux(s.retraites, 2025, 2030):.2f} | {taux(s.pension_reelle, 2025, 2030):.2f} | "
                         f"{taux(s.masse_reelle, 2025, 2030):.2f} | {taux(s.pension_reelle, 2030, 2045):.2f} | "
                         f"{taux(s.masse_reelle, 2030, 2045):.2f} | {taux(s.masse_reelle, 2025, 2036):.2f} |")
    sal_r = {t: sal[t] / prix[t] for t in range(2024, 2047)}
    L += ["", "Salaire réel M8 p10 (%/an) : " + ", ".join(f"{a}-{b} : {taux(pd.Series(sal_r), a, b):.2f}" for a, b in ((2025, 2030), (2030, 2036), (2036, 2045))), ""]
    (OUT / "p_sensibilite_salaires.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
