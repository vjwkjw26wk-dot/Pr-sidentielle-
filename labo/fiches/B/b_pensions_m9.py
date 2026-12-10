"""Chantier B — masse des pensions de M9 confrontée aux données (SESPROS) et aux projections (COR 2026, Ageing Report 2024).

1. Rétropolation 2008-2025 : M9 (calé sur 2015) contre la masse de droit direct et le nombre de bénéficiaires observés
   (Eurostat spr_exp_pens OLD, spr_pns_ben OLD_TOT) [D].
2. M9 isolé du modèle macro : salaire moyen réel +0,7 %/an (hypothèse de productivité du COR) et prix +1,75 %/an [H]
   après 2025, législation actuelle ; croissance annuelle des retraités, de la pension moyenne réelle et de la masse
   réelle, comparée au tableau 2.1 du rapport annuel du COR (juin 2026) : 2025-2030 : dépenses +0,9 %, retraités +0,5 %,
   pension moyenne +0,5 % ; 2030-2045 : +0,9 / +0,8 / +0,1 [B].
3. Sensibilité de M9 à l'année de calage (2015 : défaut ; 2024 : dernière année observée)."""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / "src")]
import numpy as np, pandas as pd
import m9_retraites as M9

OUT = pathlib.Path(__file__).parent / "resultats"
COR_2026 = {"2025-2030": {"depenses": 0.9, "retraites": 0.5, "pension_moyenne": 0.5, "pib": 1.1},
            "2030-2045": {"depenses": 0.9, "retraites": 0.8, "pension_moyenne": 0.1, "pib": 0.9}}


def retro(P):
    o = P.obs
    rows = []
    for t in range(2008, 2025):
        nb, ma = P.masse(t)
        rows.append(dict(annee=t, retraites_m9=nb / 1e6, retraites_obs=o.retraites[t] / 1e6, masse_m9=ma / 1e9,
                         masse_obs=o.masse_droit_direct[t] / 1e3))
    d = pd.DataFrame(rows).set_index("annee")
    d["ecart_masse_%"] = 100 * (d.masse_m9 / d.masse_obs - 1)
    d["ecart_retraites_%"] = 100 * (d.retraites_m9 / d.retraites_obs - 1)
    d["ecart_pension_moyenne_%"] = 100 * ((d.masse_m9 / d.retraites_m9) / (d.masse_obs / d.retraites_obs) - 1)
    return d


def isole(P, g_sal_reel=0.007, g_prix=0.0175, fin=2045):
    sal = {t: P._sal(t) for t in range(1940, 2025)}
    prix = {t: P._prix(t) for t in range(1940, 2026)}
    sal[2025] = sal[2024] * 1.019            # salaire moyen par tête 2025 (comptes nationaux : ≈ +1,9 %) [D approx.]
    for t in range(2026, fin + 1):
        prix[t] = prix[t - 1] * (1 + g_prix)
        sal[t] = sal[t - 1] * (1 + g_prix) * (1 + g_sal_reel)
    v = {}
    for t in range(2025, fin + 1):
        nb, ma = P.masse(t, salaires=sal, prix=prix)
        v[t] = (nb, ma / prix[t])
    out = {}
    for a, b in ((2025, 2030), (2030, 2036), (2030, 2045), (2025, 2036)):
        g = lambda x0, x1: 100 * np.log(x1 / x0) / (b - a)  # noqa: E731
        out[f"{a}-{b}"] = {"retraites": g(v[a][0], v[b][0]), "pension_moyenne": g(v[a][1] / v[a][0], v[b][1] / v[b][0]),
                           "depenses": g(v[a][1], v[b][1])}
    return out


def main():
    res, L = {}, ["# Chantier B — pensions de M9, données et projections du COR", ""]
    for an in (2015, 2024):
        P = M9.Pensions(M9.ActiviteSeniors(), annee_calage=an)
        d = retro(P)
        res[f"calage_{an}"] = {"retro": d.round(4).to_dict(), "isole": isole(P), "nu": P.nu, "pi": P.pi}
        L += [f"## Calage {an} (ν = {P.nu:.1f}, π = {P.pi:.4f})", "", "| Année | Masse M9 / observée (Md€) | Écart masse | Écart retraités | Écart pension moyenne |",
              "|---|---|---|---|---|"]
        for t in (2010, 2015, 2019, 2022, 2023, 2024):
            r = d.loc[t]
            L.append(f"| {t} | {r.masse_m9:.1f} / {r.masse_obs:.1f} | {r['ecart_masse_%']:+.1f} % | {r['ecart_retraites_%']:+.1f} % | {r['ecart_pension_moyenne_%']:+.1f} % |")
        L += ["", "M9 isolé (salaire réel +0,7 %/an, prix +1,75 %/an), croissance annuelle (%) :", "",
              "| Période | Retraités M9 | Pension moyenne réelle M9 | Masse réelle M9 | COR 2026 (retraités / pension / dépenses) |", "|---|---|---|---|---|"]
        for per, x in res[f"calage_{an}"]["isole"].items():
            c = COR_2026.get(per) or ({"retraites": float("nan"), "pension_moyenne": float("nan"), "depenses": float("nan")})
            L.append(f"| {per} | {x['retraites']:.2f} | {x['pension_moyenne']:.2f} | {x['depenses']:.2f} | "
                     f"{c['retraites']:.1f} / {c['pension_moyenne']:.1f} / {c['depenses']:.1f} |")
        L.append("")
    (OUT / "b_pensions_m9.json").write_text(json.dumps(res, indent=1, default=float))
    (OUT / "b_pensions_m9.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
