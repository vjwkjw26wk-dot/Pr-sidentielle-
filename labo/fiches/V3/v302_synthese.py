"""V3-02 — Synthèse de la campagne dynamique (v301) : tableaux du rapport 37 (statique / hybride / dynamique / boucle),
contrôles de cohérence et indicateurs par génération.

Usage : python3 labo/fiches/V3/v302_synthese.py [--conf p5]
Sortie : labo/fiches/V3/resultats/v302_synthese_<conf>.json et v302_tableaux_<conf>.md
"""
import argparse, json, pathlib, pickle, sys, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R), str(R / "tests"), str(R / "labo" / "banc"), str(pathlib.Path(__file__).parent)]
import numpy as np, pandas as pd
import m32_population_dynamique as M32, m34_moteur_dynamique as M34

RES = pathlib.Path(__file__).parent / "resultats"
CANDIDATS = {"melenchon": "Mélenchon", "le_pen": "Le Pen", "philippe": "Philippe"}
HOR = (2027, 2031, 2036)


def pct_nv(S, M0):
    """Effet statique moyen (% du revenu disponible) et par décile de 2024."""
    com = S.index.intersection(M0.index)
    w = M0.poids[com] * M0.npers[com]
    d = M34.deciles(M0.nv[com], w)
    dr = (S.revenu[com] - M0.revenu[com])
    tot = float((dr * M0.poids[com]).sum() / (M0.revenu[com] * M0.poids[com]).sum() * 100)
    dec = {int(k): float((dr[i] * M0.poids[com][i]).sum() / (M0.revenu[com][i] * M0.poids[com][i]).sum() * 100)
           for k, i in d.groupby(d).groups.items()}
    return tot, dec


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--conf", default="p5"); a = ap.parse_args()
    ref = pickle.load(open(RES / f"v301_reference_{a.conf}.pkl", "rb"))
    mac_ref = M34.preparer_macro(ref["macro"])
    out = {"controles": {}, "programmes": {}}
    # ------------------------------------------------------------------ contrôles de la référence
    J = ref["journal_demo"]
    out["controles"]["demographie"] = [{"annee": j["annee"], "deces_rapport_insee": j["deces_pondere"] / j["deces_insee"],
                                        "naissances_rapport": j["naissances_pondere"] / j["naissances_attendues"],
                                        "calage_ecart_avant": j["calage"]["ecart_relatif_max_avant"],
                                        "facteurs": (j["calage"]["facteur_min"], j["calage"]["facteur_max"])} for j in J]
    pers = ref["personnes"]
    out["controles"]["structure"] = {t: M32.indicateurs(pers[t].assign(vivant=True)) for t in sorted(pers) if t in (2024, 2030, 2036)}
    Jm = {j["annee"]: j for j in ref["journal_m33"]}
    out["controles"]["marche_travail"] = {t: {"chomage_micro": 100 * j["taux_chomage_micro"], "chomage_macro": float(mac_ref.chomage[t]),
                                              "alignement_salaires": j["facteur_alignement_salaires"],
                                              "emploi_micro_M": j["emploi_pondere"] / 1e6, "emploi_macro_k": float(mac_ref.emploi[t]),
                                              "liquidations_k": j["liquidations_pondere"] / 1e3} for t, j in Jm.items()}
    M = ref["menages"]
    out["controles"]["revenus"] = {t: {"revenu_micro_Md": float((M[t].revenu * M[t].poids).sum() / 1e9),
                                       "rdb_macro_indice": float(mac_ref.rdb[t] / mac_ref.rdb[2024]),
                                       "revenu_micro_indice": float((M[t].revenu * M[t].poids).sum() / (M[2024].revenu * M[2024].poids).sum()),
                                       **{k: float((M[t][k] * M[t].poids).sum() / 1e9) for k in ("salaires", "chomage", "pensions", "patrimoine", "prest", "ir")}}
                                   for t in sorted(M)}
    # ------------------------------------------------------------------ programmes
    lignes = []
    for c, nom in CANDIDATS.items():
        f = RES / f"v301_{c}_{a.conf}.pkl"
        if not f.exists():
            continue
        s = pickle.load(open(f, "rb"))
        o = {}
        S0, M0 = s["S"][2024], ref["menages"][2024]
        o["S"] = dict(zip(("moyen_pct", "deciles_pct"), pct_nv(S0, M0)))
        o["H"], o["D0"], o["D"] = {}, {}, {}
        # lecture hybride recalculée (convention corrigée de v301.hybride_m16) ; informations M16 de la traduction
        import v301_dynamique as V
        import m23_regimes as G
        trad, capt = V.traduire_capture(c, G.Environnement.charger(a.conf, "part_constante"), G.Environnement.charger(a.conf, "historique"))
        s["H"] = V.hybride_m16(None, ref, {"menages": s["S"]}, s["macro_D0"], ref["macro"], capt["info"],
                               [t for t in HOR if t in ref["menages"]], V.seniors_m16(trad, s["macro_D0"], ref["macro"]))
        for t in HOR:
            h = s["H"].get(t) or s["H"].get(str(t))
            if h:
                o["H"][t] = {"moyen_pct": h["global"]["pct_moyen"], "gagnants": h["global"]["part_gagnants"],
                             "perdants": h["global"]["part_perdants"], "residuel_pct": h["global"]["coherence"]["residuel_pct"],
                             "deciles": {k: v["pct"] for k, v in h["decile"].items()},
                             "age": {k: v["pct"] for k, v in h["age"].items()}}
            for cle in ("D0", "D"):
                if t in s[cle]["menages"] and t in ref["menages"]:
                    o[cle][t] = M34.comparer(ref, s[cle], t)
        aD0, aD = s["macro_D0"], s["macro_D"]
        # cohérence micro-macro (comme le résiduel C1 de M16) : Δ revenu disponible réel des ménages (micro, euros
        # constants de chaque monde) contre Δ revenu disponible brut réel macroéconomique, et décomposition micro
        o["coherence"] = {}
        for t in HOR:
            if t not in s["D"]["menages"]:
                continue
            A, B = ref["menages"][t], s["D"]["menages"][t]
            R0 = float((A.revenu * A.poids).sum())
            pr = float(np.log(aD.pc[t] / ref["macro"].pc[t]))
            mic = float(np.log((B.revenu * B.poids).sum() / R0) - pr)
            mac = float(np.log(aD.rdb[t] / aD.pc[t] / (ref["macro"].rdb[t] / ref["macro"].pc[t])))
            o["coherence"][t] = {"micro_reel_pct": 100 * mic, "macro_reel_pct": 100 * mac, "residuel_pt": 100 * (mac - mic),
                                 "prix_pct": 100 * pr,
                                 "composantes_pct": {k: 100 * float((B[k] * B.poids).sum() - (A[k] * A.poids).sum()) / R0
                                                     for k in ("salaires", "chomage", "pensions", "patrimoine", "prest", "ir", "csg", "transferts")},
                                 "alignement_pensions": s["D"].get("alignement_pensions", {}).get(t)}
        o["macro"] = {t: {"pib_D0": float(100 * np.log(aD0.pib[t] / ref["macro"].pib[t])), "pib_D": float(100 * np.log(aD.pib[t] / ref["macro"].pib[t])),
                          "conso_D0": float(100 * np.log(aD0.c[t] / ref["macro"].c[t])), "conso_D": float(100 * np.log(aD.c[t] / ref["macro"].c[t])),
                          "chomage_D0": float(aD0.chomage[t] - ref["macro"].chomage[t]), "chomage_D": float(aD.chomage[t] - ref["macro"].chomage[t]),
                          "dette_D0": float(aD0.dette_pib[t] - ref["macro"].dette_pib[t]), "dette_D": float(aD.dette_pib[t] - ref["macro"].dette_pib[t])}
                      for t in HOR}
        o["iterations"] = s["iterations"]
        o["conso_statique_M€"] = s["iterations"][0].get("conso_statique_M€")
        try:
            g = M34.trajectoires_generations(ref, s["D"], [t for t in M34.ANNEES if t in s["D"]["menages"]])
            o["generations"] = {f"{k[0]}|{k[1]}": v.to_dict() for k, v in g.iterrows()}
        except Exception as e:  # noqa: BLE001
            o["generations"] = {"erreur": str(e)}
        out["programmes"][c] = o
        for t in HOR:
            lignes.append({"programme": nom, "annee": t, "S_moyen": o["S"]["moyen_pct"],
                           "H_moyen": (o["H"].get(t) or {}).get("moyen_pct"), "D0_moyen": (o["D0"].get(t) or {}).get("global", {}).get("pct"),
                           "D_moyen": (o["D"].get(t) or {}).get("global", {}).get("pct"),
                           "PIB_D0": o["macro"][t]["pib_D0"], "PIB_D": o["macro"][t]["pib_D"],
                           "RDB_reel_macro": (o["coherence"].get(t) or {}).get("macro_reel_pct"),
                           "residuel_pt": (o["coherence"].get(t) or {}).get("residuel_pt")})
    (RES / f"v302_synthese_{a.conf}.json").write_text(json.dumps(out, indent=1, default=float, ensure_ascii=False))
    if lignes:
        T = pd.DataFrame(lignes)
        (RES / f"v302_tableaux_{a.conf}.md").write_text(T.round(2).to_markdown(index=False))
        print(T.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
