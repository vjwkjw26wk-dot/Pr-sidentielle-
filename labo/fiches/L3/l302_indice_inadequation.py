"""L3 — indice d'inadéquation calculé sur la projection M37 (lecture seule de M37, aucune simulation du cœur M8).

Deux indices par année t, sur les domaines de métiers d (PCS à 2 positions) :
  p_d = postes à pourvoir_d / Σ postes (demande de flux)
  s_d = (jeunes débutants_d + nouveaux immigrés en emploi_d + reconversions_d) / Σ (offre de flux)
  I_S(t)  = 1 − Σ_d p_d^α s_d^(1−α), α = 0,5          (indice de Şahin, Song, Topa et Violante 2014, éq. 8, appliqué
                                                         aux flux : part des embauches perdues par mauvaise allocation)
  I_JR(t) = ½ Σ_d |p_d − s_d|                         (indice de dissimilarité de Jackman et Roper 1987)
Lecture : I_S est la part des appariements « perdus » si les entrants restaient dans le domaine où ils arrivent,
par rapport à une allocation optimale (même efficacité d'appariement dans tous les domaines [H]).

Exécution : profil de sortie « m36 » [H] (contrôle de M37 ; le profil M9 nécessite l'estimation de M9) et trajectoire
d'emploi par branche de référence (p8, R2 : labo/fiches/C/resultats/c0_emploi_branches_p8R2.csv).
Sortie : labo/fiches/L3/resultats/l302_indice.csv et l302_indice.md.
"""
import pathlib
import sys

import numpy as np
import pandas as pd

R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src")]
import m37_metiers as C  # noqa: E402

OUT = pathlib.Path(__file__).parent / "resultats"
ALPHA = 0.5


def indices(p: dict, colonnes_offre=("debutants", "immigres", "reconversions")) -> pd.DataFrame:
    r = p["par_domaine"]
    rows = []
    for t, x in r.groupby("annee"):
        x = x[x.domaine != "ZZ"]
        dem = x.postes.clip(lower=0).values
        off = x[list(colonnes_offre)].sum(axis=1).clip(lower=0).values
        if dem.sum() <= 0 or off.sum() <= 0:
            continue
        pd_, sd = dem / dem.sum(), off / off.sum()
        rows.append({"annee": t, "I_S": 1 - float(np.sum(pd_ ** ALPHA * sd ** (1 - ALPHA))),
                     "I_JR": 0.5 * float(np.abs(pd_ - sd).sum()),
                     "postes_k": dem.sum() / 1e3, "offre_k": off.sum() / 1e3})
    return pd.DataFrame(rows).set_index("annee")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ref = C.projeter(source_sortie="m36")
    I0 = indices(ref)
    # Variante : reconversions ciblées (20 000 par an vers les 5 domaines au plus fort déséquilibre de la référence)
    s = C.synthese(ref)
    cibles = [d for d in s.index if d != "ZZ"][:5]
    rc = C.levier_reconversions({d: 20000 / len(cibles) for d in cibles}, debut=2027)
    var = C.projeter(source_sortie="m36", reconversions=rc)
    I1 = indices(var)
    tab = I0.join(I1[["I_S", "I_JR"]], rsuffix="_reconv20k")
    tab.to_csv(OUT / "l302_indice.csv")
    lignes = ["# L3-02 — Indice d'inadéquation sur les flux projetés par M37 (référence p8 R2, sortie M36 [H])", "",
              f"Domaines cibles de la variante (20 000 reconversions/an à partir de 2027) : {', '.join(cibles)}", "",
              tab.round(4).to_markdown(), ""]
    (OUT / "l302_indice.md").write_text("\n".join(lignes), encoding="utf-8")
    print("\n".join(lignes))


if __name__ == "__main__":
    main()
