"""C3 — Rétrosimulation dynamique hors cœur des équations du commerce (2000-2019 et 2010-2019), comparée aux équations
du cœur M7 (exportations en différences ; importations κ = 1,37 avec tendance linéaire).
Usage : python3 labo/fiches/C3/c3_retrosimulation.py"""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(pathlib.Path(__file__).parent)]
import numpy as np, pandas as pd
import m7_equations as E
import m40_commerce as C3
from c3_estimation import donnees

OUT = pathlib.Path(__file__).parent / "resultats"


def coeur(d, m, debut, fin):
    """Équations du cœur (M7, 1997-2019), simulées dynamiquement de la même façon."""
    rx = E.exportations(m).res.params
    rm = E.importations(m).res.params
    lx, lm = {debut - 1: d.lx[debut - 1]}, {debut - 1: d.lm[debut - 1]}
    for t in range(debut, fin + 1):
        lx[t] = lx[t - 1] + rx["const"] + rx["dldm"] * (d.ldm_ue[t] - d.ldm_ue[t - 1]) + rx["dlprel"] * (d.lrp_ue[t] - d.lrp_ue[t - 1])
        lm[t] = lm[t - 1] + (rm["const"] + rm["dld"] * (d.ld[t] - d.ld[t - 1]) + rm["dlprel"] * (d.lpm[t] - d.lpm[t - 1])
                             + rm["lm_1"] * lm[t - 1] + rm["ld_1"] * d.ld[t - 1] + rm["lprel_1"] * d.lpm[t - 1] + rm["t"] * (t - 2010))
    return lx, lm


def main():
    m, d = donnees()
    L = ["# C3 — Rétrosimulation dynamique hors cœur (demande, prix et demande mondiale observés)", "",
         "Écarts simulé − observé en % (log × 100). RMSE en niveau ; dernière année ; pas de terme de calage.", ""]
    rows = []
    for debut, fin in ((2000, 2019), (2010, 2019)):
        for nom, f in (("C3 (commerce_v1)", lambda: C3.simuler_equations(d, debut, fin)), ("cœur M7", lambda: coeur(d, m, debut, fin))):
            lx, lm = f()
            ex_ = np.array([lx[t] - d.lx[t] for t in range(debut, fin + 1)]) * 100
            em_ = np.array([lm[t] - d.lm[t] for t in range(debut, fin + 1)]) * 100
            rows.append({"période": f"{debut}-{fin}", "équations": nom, "X RMSE %": np.sqrt((ex_ ** 2).mean()), f"X écart final %": ex_[-1],
                         "X écart max %": ex_[np.abs(ex_).argmax()], "M RMSE %": np.sqrt((em_ ** 2).mean()), "M écart final %": em_[-1],
                         "M écart max %": em_[np.abs(em_).argmax()]})
    L += [pd.DataFrame(rows).set_index(["période", "équations"]).round(2).to_markdown(), ""]
    # hors échantillon 2022-2024 (départ 2021 observé)
    lx, lm = C3.simuler_equations(d, 2022, 2024)
    L += ["Hors échantillon 2022-2024 (départ 2021) : " + ", ".join(f"{t} X {100 * (lx[t] - d.lx[t]):+.1f} % / M {100 * (lm[t] - d.lm[t]):+.1f} %"
                                                                    for t in range(2022, 2025)), ""]
    (OUT / "c3_retrosimulation.md").write_text("\n".join(L))
    print("\n".join(L))


if __name__ == "__main__":
    main()
