"""Chantier C — essor de l'apprentissage 2016-2025 et réponse aux aides à l'embauche.

Données ouvertes :
- recensements 2016 et 2022 (contrats d'apprentissage ou de professionnalisation, EMPL = 11) [D] ;
- enquête Emploi 2019-2025 (salariés en alternance ou stage, STATUTDET = 24 ; diplôme le plus élevé déjà obtenu DIP7) [D].
Barème des aides (1re année, contrats d'un majeur, entreprise de moins de 250 salariés ; moyenne annuelle au prorata
des mois) [D, décrets] :
- préparation d'un diplôme ≤ bac (« infra ») : aide unique 4 125 € (2019) ; aide exceptionnelle 8 000 € de juillet 2020
  à décembre 2022 ; 6 000 € en 2023-2024 ; 5 000 € à partir du 24 février 2025 ;
- préparation d'un diplôme du supérieur (« sup ») : 0 € en 2019 ; mêmes montants ensuite.
Identification (doubles différences) : les deux groupes connaissent la loi du 5 septembre 2018 et la conjoncture
(effets d'année) ; l'aide augmente plus pour « sup » entre 2019 et 2021-2022 (+8 000 € contre +3 875 €). Groupes
approchés par le diplôme déjà obtenu : bac ou plus (DIP7 1-4) = sup ; moins que le bac (5-7) = infra [A].
  ln S_gt = α_g + δ_t + θ · aide_gt/1000 + ε  (stock d'alternants en emploi, g ∈ {infra, sup}, t = 2019…2025)
θ : semi-élasticité du stock à 1 000 € d'aide. Limite : la loi de 2018 a surtout ouvert l'apprentissage dans le
supérieur (création de CFA, âge limite porté à 29 ans) : θ est un majorant de l'effet propre de l'aide.
Part des apprentis supplémentaires qui sont des emplois nets : Δ(taux d'emploi des 15-24 ans) / Δ(taux d'alternance des
15-24 ans), 2019 → 2023-2024 [E, fragile : conjoncture].
Sortie : resultats/c3_apprentissage.md, c_parametres_estimes.json (clé « apprentissage »).
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(pathlib.Path(__file__).parent)]
import eec  # noqa: E402
import m37_metiers as C  # noqa: E402

OUT = pathlib.Path(__file__).parent / "resultats"
AIDE = {"infra": {2019: 4125, 2020: (4125 * 6 + 8000 * 6) / 12, 2021: 8000, 2022: 8000, 2023: 6000, 2024: 6000,
                  2025: (6000 * 1.8 + 5000 * 10.2) / 12},
        "sup": {2019: 0, 2020: 8000 * 6 / 12, 2021: 8000, 2022: 8000, 2023: 6000, 2024: 6000, 2025: (6000 * 1.8 + 5000 * 10.2) / 12}}


def series_eec():
    rows = []
    for a in range(2019, 2026):
        try:
            d = eec.lire(a)
        except Exception as e:  # noqa: BLE001
            print("EEC", a, e)
            continue
        if "STATUTDET" not in d:
            print("EEC", a, "sans STATUTDET")
            continue
        emp = d[d.ACTEU == "1"]
        alt = emp[emp.STATUTDET == "24"]
        grp = np.where(alt.DIP7.isin(["1", "2", "3", "4"]), "sup", np.where(alt.DIP7.isin(["5", "6", "7"]), "infra", "nr"))
        s = alt.groupby(grp).EXTRIAN.sum()
        j = d[d.AGE6 == "15"]
        pop = j.EXTRIAN.sum()
        rows.append({"annee": a, "infra": s.get("infra", np.nan), "sup": s.get("sup", np.nan), "total": alt.EXTRIAN.sum(),
                     "taux_emploi_15_24": j[j.ACTEU == "1"].EXTRIAN.sum() / pop,
                     "taux_alternance_15_24": j[(j.ACTEU == "1") & (j.STATUTDET == "24")].EXTRIAN.sum() / pop,
                     "n_obs_alternants": int(len(alt))})
    return pd.DataFrame(rows).set_index("annee")


def did(S: pd.DataFrame, annees) -> dict:
    """MCO à effets fixes groupe et année sur ln S (2 groupes) ; écart type par bootstrap sur les résidus [E]."""
    x = []
    for a in annees:
        for gname in ("infra", "sup"):
            x.append({"annee": a, "g": gname, "y": np.log(S.loc[a, gname]), "aide": AIDE[gname][a] / 1000})
    d = pd.DataFrame(x)
    z = d[["y", "aide"]].copy()
    for _ in range(100):
        z = z - z.groupby(d.g).transform("mean")
        z = z - z.groupby(d.annee).transform("mean")
    th = float((z.aide * z.y).sum() / (z.aide ** 2).sum())
    u = z.y - th * z.aide
    dof = len(d) - 1 - (d.g.nunique() - 1) - (d.annee.nunique() - 1) - 1
    se = float(np.sqrt((u ** 2).sum() / max(dof, 1) / (z.aide ** 2).sum()))
    return {"theta": th, "se": se, "n": len(d), "annees": list(annees)}


def main():
    OUT.mkdir(exist_ok=True)
    S = series_eec()
    rp = {}
    for a in (2016, 2022):
        g = C.agregats_rp(a)
        e = g[(g.statut == "emploi") & (g.apprenti == 1)]
        rp[a] = {"total": float(e.poids.sum()), "infra_niv": float(e[e.niveau.isin(["N1", "N2"])].poids.sum()),
                 "bac_plus": float(e[~e.niveau.isin(["N1", "N2", "ZZ"])].poids.sum())}
    res = {"rp": rp, "eec": S.round(4).to_dict(orient="index")}
    ok = [a for a in S.index if a <= 2024 and np.isfinite(S.loc[a, ["infra", "sup"]]).all()]
    if 2019 in ok and len(ok) >= 3:
        res["did_2019_2024"] = did(S, ok)
        res["did_2019_2022"] = did(S, [a for a in ok if a <= 2022])
        th = res["did_2019_2024"]["theta"]
        # contrôle hors échantillon : 2025 (aide 6 000 → ≈ 5 150 €, les deux groupes)
        if 2025 in S.index:
            pred = th * (AIDE["sup"][2025] - AIDE["sup"][2024]) / 1000
            obs = float(np.log(S.loc[2025, "total"] / S.loc[2024, "total"]))
            res["controle_2025"] = {"prevu_dln": pred, "observe_dln": obs}
        b = [a for a in (2023, 2024) if a in S.index]
        dte = float(S.loc[b, "taux_emploi_15_24"].mean() - S.loc[2019, "taux_emploi_15_24"])
        dta = float(S.loc[b, "taux_alternance_15_24"].mean() - S.loc[2019, "taux_alternance_15_24"])
        res["part_emplois_nets"] = {"valeur": dte / dta if dta else None, "d_taux_emploi": dte, "d_taux_alternance": dta}
        par = C.parametres_estimes()
        par["apprentissage"] = {"semi_elasticite_par_1000eur": th, "se": res["did_2019_2024"]["se"],
                                "stock_2024": float(S.loc[max(ok), "total"]),
                                "part_emplois_nets": float(np.clip(dte / dta, 0, 1)) if dta else None,
                                "aide_base_eur": 5000.0, "part_1re_annee": 0.5,
                                "source": "labo/fiches/C/c3_apprentissage.py (EEC 2019-2024, doubles différences)",
                                "etiquette": "[E] majorant (loi de 2018 confondue)"}
        C.PARAMETRES_ESTIMES.write_text(json.dumps(par, indent=1, ensure_ascii=False))
    (OUT / "c3_apprentissage.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float))
    L = ["# C3 — Essor de l'apprentissage et réponse aux aides", "",
         f"Recensement (contrats d'apprentissage ou de professionnalisation en emploi) : {rp[2016]['total']/1e3:.0f} milliers (RP 2016, collectes 2014-2018) → {rp[2022]['total']/1e3:.0f} milliers (RP 2022, collectes 2020-2024) ; titulaires du bac ou plus : {rp[2016]['bac_plus']/1e3:.0f} → {rp[2022]['bac_plus']/1e3:.0f} milliers ; moins que le bac : {rp[2016]['infra_niv']/1e3:.0f} → {rp[2022]['infra_niv']/1e3:.0f} milliers.", "",
         "Enquête Emploi (salariés en alternance ou stage, milliers ; taux parmi les 15-24 ans) :", "",
         (S.assign(infra=S.infra / 1e3, sup=S.sup / 1e3, total=S.total / 1e3)).round(3).to_markdown(), ""]
    if "did_2019_2024" in res:
        d = res["did_2019_2024"]
        L += [f"Doubles différences 2019-2024 : θ = {d['theta']:.3f} (erreur type {d['se']:.3f}) par 1 000 € d'aide (semi-élasticité du stock d'alternants) ; 2019-2022 : {res['did_2019_2022']['theta']:.3f} ({res['did_2019_2022']['se']:.3f}).",
              f"Part des alternants supplémentaires qui sont des emplois nets (15-24 ans, 2019 → 2023-2024) : {res['part_emplois_nets']['valeur']:.2f}." if res['part_emplois_nets']['valeur'] is not None else ""]
        if "controle_2025" in res:
            c = res["controle_2025"]
            L.append(f"Contrôle 2025 (baisse de l'aide) : variation prévue {100*c['prevu_dln']:.1f} %, observée {100*c['observe_dln']:.1f} % (conjoncture comprise).")
    (OUT / "c3_apprentissage.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
