"""Chantier C — projection des métiers reliée à la trajectoire de référence du cœur (p8 + R2).

Sorties (resultats/) : c1_derive.json (dérive des structures de métiers et persistance), c1_totaux.json (postes à
pourvoir, départs, débutants : 2023-2032 et 2033-2047, variantes), c1_domaines.csv (synthèse par domaine 2023-2032),
c1_projection.md (tableaux pour le rapport), c1_emploi_par_niveau.csv (série pour le cœur et M36).
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src")]
import m36_competences as M36  # noqa: E402
import m37_metiers as C  # noqa: E402

OUT = pathlib.Path(__file__).parent / "resultats"


def main():
    OUT.mkdir(exist_ok=True)
    der = C.derive_metiers()
    dj = {"rho": der["rho"], "rho_se": der["rho_se"], "corr_d1_d2": der["corr"], "n_cellules": der["n"],
          "periode": der["periode"]}
    eb = C.emploi_branches()
    var = {
        "central": dict(),
        "sans_derive": dict(derive=False),
        "sortie_m36": dict(source_sortie="m36"),
        "age_62_ans": dict(regle="2010"),
    }
    res, P = {}, {}
    for k, kw in var.items():
        p = C.projeter(eb, **kw)
        P[k] = p
        res[k] = {"2023_2032": C.totaux(p, 2023, 2032), "2033_2047": C.totaux(p, 2033, 2047)}
    # sensibilité : persistance de la dérive à ±1 erreur type
    for nom, dr in (("rho_bas", der["rho"] - der["rho_se"]), ("rho_haut", der["rho"] + der["rho_se"])):
        d2 = dict(der); d2["rho"] = dr; d2["beta"] = max(dr, 0.0) * der["d2"].where(der["beta"] != 0, 0.0)
        C._DERIVE["d"] = d2
        p = C.projeter(eb)
        res[nom] = {"2023_2032": C.totaux(p, 2023, 2032), "2033_2047": C.totaux(p, 2033, 2047)}
    C._DERIVE.pop("d", None)
    # contrôle M36 : départs sur 10 ans avec le profil [H] de M36, sans entrée
    m36_dep = float(M36.departs_retraite(10).departs_k.sum() / 10)
    res["controle_m36_departs_k_par_an"] = m36_dep
    (OUT / "c1_totaux.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    (OUT / "c1_derive.json").write_text(json.dumps(dj, indent=1))
    s = C.synthese(P["central"], 2023, 2032)
    s.to_csv(OUT / "c1_domaines.csv")
    niv = P["central"]["emploi_par_niveau"]
    niv.to_csv(OUT / "c1_emploi_par_niveau.csv")
    parts = niv.div(niv.sum(axis=1), axis=0)
    # dérive : domaines dont la part dans l'emploi change le plus (central vs sans dérive, 2035)
    dc = P["central"]["demande"]; ds = P["sans_derive"]["demande"]
    eff = (100 * (dc.loc[2035] / ds.loc[2035] - 1)).sort_values()
    t = res["central"]["2023_2032"]
    L = ["# C1 — Métiers : demande reliée aux branches du cœur, départs, postes à pourvoir, débutants", "",
         f"Trajectoire du cœur : p8 + R2 (emploi des 25 branches marchandes et emploi non marchand ventilé en L, O, P, Q). Champ : actifs occupés du recensement 2022 (28,3 M).", "",
         f"Dérive des structures de métiers (recensements 2011-2016-2022) : persistance ρ = {der['rho']:.2f} (erreur type {der['rho_se']:.2f}, corrélation {der['corr']:.2f}, {der['n']} cellules branche × domaine).", "",
         "## Totaux annuels moyens (milliers)", "",
         "| Variante | Période | Départs | Créations nettes | Postes à pourvoir | Part des remplacements | Jeunes débutants | Nouveaux immigrés en emploi | Déséquilibre net | Somme des déséquilibres positifs | Mobilité nette | Déséquilibre après mobilités |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, r in res.items():
        if not isinstance(r, dict):
            continue
        for per, v in r.items():
            L.append(f"| {k} | {per} | {v['departs']:.0f} | {v['creations']:.0f} | {v['postes']:.0f} | {100*v['part_remplacement']:.0f} % | {v['debutants']:.0f} | {v['immigres']:.0f} | {v['desequilibre']:.0f} | {v['desequilibre_positif']:.0f} | {v.get('mobilite', float('nan')):.0f} | {v.get('desequilibre_apres_mobilite', float('nan')):.0f} |")
    L += ["", f"Contrôle : départs avec le profil de sortie [H] de M36 sans entrée (10 ans) : {m36_dep:.0f} milliers par an.", "",
          "## Domaines, 2023-2032 (moyennes annuelles, milliers ; taux en % de l'emploi)", "",
          s[["intitule", "emploi", "departs", "creations", "postes", "debutants", "immigres", "desequilibre_pct", "mobilite", "desequilibre_apres_mobilite_pct", "taux_departs_pct"]].round(1).to_markdown(), "",
          "## Effet de la dérive des structures sur l'emploi par domaine en 2035 (% par rapport à structures constantes)", "",
          pd.DataFrame({"effet_pct": eff, "intitule": [C.DOMAINES[d] for d in eff.index]}).round(1).to_markdown(), "",
          "## Emploi par niveau de diplôme (part, %)", "",
          (100 * parts.loc[[2022, 2027, 2032, 2037, 2042, 2047]]).round(1).to_markdown(), ""]
    (OUT / "c1_projection.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:30]))


if __name__ == "__main__":
    main()
