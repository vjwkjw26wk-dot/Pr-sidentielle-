"""Validation de m29 contre le recensement 2022 : taux d'emploi et d'activité par sexe et durée de séjour (15-64 et
25-54 ans), pour un flux constant d'entrées de composition 2024 pendant 30 ans (état quasi stationnaire)."""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R / "src"))
import pandas as pd, m29_migrations as M
RP = {  # recensement 2022, immigrés, taux d'emploi (15-64 ; 25-54) — labo/fiches/IMM/rp2022_synthese.md
    ("H", "<5"): (0.534, 0.638), ("F", "<5"): (0.350, 0.406), ("H", "5-9"): (0.696, 0.771), ("F", "5-9"): (0.485, 0.531),
    ("H", "10-19"): (0.736, 0.817), ("F", "10-19"): (0.563, 0.616), ("H", "20-29"): (0.773, 0.808), ("F", "20-29"): (0.635, 0.664)}
def comparer(param=None):
    sc = M.Scenario("stationnaire", entrees={m: {"facteur": 1.0, "debut": 2000} for m in M.MOTIFS}, parametres=param or {})
    r = M.projeter(sc, range(2000, 2031))
    N, D, p = r.attrs["etat"]
    rows = []
    for ages, k in (((15, 64), 0), ((25, 54), 1)):
        t = M.taux_par_duree(N, p, ages)
        for _, x in t.iterrows():
            rows.append({"ages": f"{ages[0]}-{ages[1]}", "sexe": x.sexe, "duree": x.duree, "m29": round(x.taux_emploi, 3),
                         "RP2022": RP[(x.sexe, x.duree)][k], "ecart": round(x.taux_emploi - RP[(x.sexe, x.duree)][k], 3)})
    return pd.DataFrame(rows)
if __name__ == "__main__":
    d = comparer()
    print(d.to_string(index=False)); print("écart absolu moyen", d.ecart.abs().mean().round(3))
    (pathlib.Path(__file__).parent / "validation_rp2022.md").write_text(d.to_markdown(index=False) + f"\n\nÉcart absolu moyen : {d.ecart.abs().mean():.3f}\n")
