"""L1-02 — Dette endogène : référence et tests de validation du lot 1.

Compare, pour la référence (règle R2) et trois chocs :
  A  p5 (v4.0) : taux exogènes, OAT gelée à 4,89 %                       — version de départ
  B  p6 + régime lot 1 : BCE, prime souveraine non linéaire (central proposé)
  C  p6 + régime lot 1 + Fisher (contrôle : l'OAT suit aussi l'inflation française)
Chocs : inflation mondiale +1 pt/an (prix mondiaux, importations et inflation de la zone euro), productivité +0,1 pt/an,
consommation publique +2 % ; tous permanents à partir de 2027/2028, en écart à la référence du même monde.
Indicateurs : dette (% PIB, Md€ courants, Md€ constants de 2026 — déflatée par le prix de la consommation), OAT, taux
apparent, charge d'intérêts (% PIB, € par ménage de 2026), effort budgétaire.
Ménages : 30,9 M (recensement 2022, personnes de référence) × évolution de la population totale du modèle [D/H : taille
moyenne des ménages constante].
Sortie : resultats/l102_diagnostic.json et .md
"""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src"), str(R / "tests"), str(R / "labo/fiches/V4")]
import numpy as np, pandas as pd
import m23_regimes as G
from v402_sensibilites import prod, inflation

OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
MENAGES_2022 = 30.907e6
ANS = (2026, 2028, 2031, 2036, 2041, 2046)


def infl_monde(dx):
    f = inflation(dx)
    def app(mod, ex):
        f(mod, ex)
    return app


def indic(b, ref=None):
    out = {}
    pc26 = float(b.pc[2026])
    for t in ANS:
        d = {"dette_pib": float(b.dette_pib[t]), "dette_Md": float(b.dette[t]) / 1e3, "dette_Md_2026": float(b.dette[t] / (b.pc[t] / pc26)) / 1e3,
             "oat": float(b.get("mon_oat", pd.Series(dtype=float)).get(t, np.nan)), "taux_apparent": float(b.taux_apparent[t]),
             "interets_pib": float(100 * b.interets[t] / b.pib_nominal[t]), "solde_pib": float(b.solde_pib[t]),
             "pib": float(b.pib[t]), "pc": float(b.pc[t]), "chomage": float(b.chomage[t]),
             "interets_par_menage_eur2026": float(b.interets[t] / (b.pc[t] / pc26)) * 1e6 / MENAGES_2022}
        if ref is not None:
            r = ref[t]
            d = {"ecart_" + k: d[k] - r[k] for k in ("dette_pib", "dette_Md", "dette_Md_2026", "oat", "taux_apparent", "interets_pib", "chomage")} | \
                {"pib_pct": 100 * np.log(d["pib"] / r["pib"]), "prix_pct": 100 * np.log(d["pc"] / r["pc"])}
        out[t] = d
    return out


def monde(conf, reg):
    env = G.Environnement.charger(conf, "part_constante")
    ref = G.simuler(env, reg)
    b = ref["trajectoire"]
    res = {"reference": indic(b), "effort": {t: float(ref["effort"].get(t, 0.0)) for t in ANS}}
    ri = res["reference"]
    chocs = {"inflation_mondiale_+1pt": (infl_monde(0.01), {t: 1.0 for t in range(2027, 2048)}),
             "productivite_+0.1pt": (prod(0.001), None),
             "conso_publique_+2pct": (lambda mod, ex: setattr(ex, "conso_publique", ex.conso_publique * pd.Series(
                 {t: (1.02 if t >= 2028 else 1.0) for t in ex.conso_publique.index})), None)}
    for nom, (f, ze) in chocs.items():
        reg_c = reg
        if ze is not None and reg.monetaire.type == "bce":
            import copy
            reg_c = copy.deepcopy(reg); reg_c.monetaire.chocs_inflation_ze = ze
        a = G.simuler(env, reg_c, G.Programme(nom, f, nom), effort_impose=ref["effort"], ref_traj=b)["trajectoire"]
        res[nom] = indic(a, ri)
    return res


def main():
    out = {"A_p5_v40": monde("p5", G.regime("R2")),
           "B_p6_lot1": monde("p6", G.regime_lot1("R2")),
           "C_p6_lot1_fisher": monde("p6", G.regime_lot1("R2", fisher=True))}
    (OUT / "l102_diagnostic.json").write_text(json.dumps(out, indent=1, default=float))
    L = ["# L1-02 — Dette endogène : référence et tests", "", "## Référence (règle R2)", "",
         "| Monde | Année | Dette % PIB | Dette Md€ 2026 | OAT % | Taux apparent % | Intérêts % PIB | € d'intérêts par ménage (2026) | Effort pt PIB |",
         "|---|---|---|---|---|---|---|---|---|"]
    for m, r in out.items():
        for t in ANS:
            x = r["reference"][t]
            L.append(f"| {m} | {t} | {x['dette_pib']:.1f} | {x['dette_Md_2026']:.0f} | {x['oat']:.2f} | {x['taux_apparent']:.2f} | {x['interets_pib']:.2f} | {x['interets_par_menage_eur2026']:.0f} | {r['effort'][t]:.2f} |")
    for nom in ("inflation_mondiale_+1pt", "productivite_+0.1pt", "conso_publique_+2pct"):
        L += ["", f"## Choc : {nom} (écarts à la référence du même monde)", "",
              "| Monde | Année | PIB % | Prix % | Dette pt PIB | Dette Md€ courants | Dette Md€ 2026 | OAT pt | Taux apparent pt | Intérêts pt PIB |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for m, r in out.items():
            for t in (2031, 2036, 2046):
                x = r[nom][t]
                L.append(f"| {m} | {t} | {x['pib_pct']:+.2f} | {x['prix_pct']:+.2f} | {x['ecart_dette_pib']:+.2f} | {x['ecart_dette_Md']:+.0f} | {x['ecart_dette_Md_2026']:+.0f} | {x['ecart_oat']:+.2f} | {x['ecart_taux_apparent']:+.2f} | {x['ecart_interets_pib']:+.2f} |")
    (OUT / "l102_diagnostic.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
