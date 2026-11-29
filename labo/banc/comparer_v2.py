"""Tableaux de comparaison v1.2 (p4) / v2 (p5) / variante p5_beta044 à partir des résultats du banc étendu.
Usage : python3 labo/banc/comparer_v2.py > labo/banc/rapports/refonte_v2.md"""
import json
import pathlib

R = pathlib.Path(__file__).resolve().parents[2]
RES = R / "labo" / "banc" / "resultats"
VERS = {"v1.2 (p4)": "refonte-v2_p4-etendu-prog.json", "v2 (p5)": "refonte-v2_p5.json",
        "v2, retraite avant V2-04 (p5, option retraite_v203)": "refonte-v2_p5_retraite-v203.json",
        "v2, transmission 1 (p5, M9 brut)": "refonte-v2_p5_transmission-1.json",
        "v2, β = 0,044 (p5_beta044)": "refonte-v2_p5_beta044.json",
        "v2, fermeture explicite (p5x, BCE, commerce estimé)": "refonte-v2_p5x.json",
        "v2, p5x + capacités exploratoires (p5x_cap)": "refonte-v2_p5x_cap.json",
        "v2, p5x avant V2-01 (élasticités −1,0 / 0,6)": "refonte-v2_p5x_avant-v204.json",
        "v2 sans maintien des seniors (p5abs)": "refonte-v2_p5abs.json"}
MESANGE = {  # pour 1 pt de PIB (cotisations, TVA : hausse) ou 1 % d'actifs ; horizons 1, 5, 10, LT
    "cotisations_employeurs": {"pib": (0.20, 0.97, 1.29, 1.73), "chomage": (-0.35, -1.32, -1.33, -1.51)},
    "tva_+2pt": {"pib": (-0.32, -0.81, -0.78, -0.70), "chomage": (0.13, 0.47, 0.29, 0.27)},
    "investissement_public": {"pib": (1.31, 0.93, 0.57, 0.22), "chomage": (-0.38, -0.38, -0.19, -0.06)},
    "population_active_-1pct": {"pib": (-0.04, -0.23, None, -0.88), "chomage": (None, None, None, None)},
}
HOR = ("2028", "2032", "2037", "2046")


def charger():
    out = {}
    for k, f in VERS.items():
        p = RES / f
        if p.exists():
            out[k] = json.loads(p.read_text())
    return out


def fmt(x, n=2):
    return "—" if x is None else f"{x:+.{n}f}".replace(".", ",")


def main():
    D = charger()
    L = ["# Refonte v2 — comparaison v1.2 / v2 (banc étendu)", "",
         "Effets en écart à la référence du même environnement, régime R2 figé, taux exogènes. Chocs permanents dès 2028 ; "
         "horizons 1, 5, 10 et 19 ans (2028, 2032, 2037, 2046). PIB en %, chômage en points, dette en points de PIB, "
         "Z = supplément de demande de fermeture (pt de PIB).", ""]
    chocs = list(next(iter(D.values()))["chocs"])
    for c in chocs:
        L += [f"## {c}", "", "| Version | PIB 1 / 5 / 10 / 19 ans | Chômage | Emploi (milliers) | Dette (pt PIB) | Z (pt PIB) |",
              "|---|---|---|---|---|---|"]
        for v, d in D.items():
            x = d["chocs"].get(c)
            if not x:
                continue
            L.append(f"| {v} | " + " / ".join(fmt(x[h]["pib_pct"]) for h in HOR) + " | "
                     + " / ".join(fmt(x[h]["chomage_pt"]) for h in HOR) + " | "
                     + " / ".join(f"{x[h]['emploi_k']:+.0f}" for h in HOR) + " | "
                     + " / ".join(fmt(x[h]["dette_pt"], 1) for h in HOR) + " | "
                     + " / ".join(fmt(x[h].get("Z_pt_pib"), 2) for h in HOR) + " |")
        if c in MESANGE:
            m = MESANGE[c]
            L.append("| Mésange 2017 (normalisé, LT au lieu de 19 ans) | " + " / ".join(fmt(v) for v in m["pib"]) + " | "
                     + " / ".join(fmt(v) for v in m["chomage"]) + " | | | |")
            L.append("")
            L.append("Normalisation : cotisations et investissement public pour 1 pt de PIB ex ante (16 Md€ ≈ 0,53 pt) ; TVA pour "
                     "1 pt de PIB de recettes (+2 pt de taux ≈ 0,53 pt) ; population active pour 1 % d'actifs.")
            for v, d in D.items():
                x = d["chocs"].get(c)
                if x and "multiplicateur" in x[HOR[0]]:
                    L.append(f"- {v} : PIB normalisé " + " / ".join(fmt(x[h]["multiplicateur"]) for h in HOR))
                elif x and c == "population_active_-1pct":
                    L.append(f"- {v} : PIB pour 1 % d'actifs " + " / ".join(fmt(x[h]["pib_pct"]) for h in HOR))
        L.append("")
    if any("programmes" in d for d in D.values()):
        L += ["## Programmes (lecture A, traductions v1.2)", "", "| Version | Candidat | PIB 5 / 10 / 20 ans (%) | Chômage (pt) | Emploi (milliers) | Dette (pt PIB) |",
              "|---|---|---|---|---|---|"]
        for c in ("melenchon", "le_pen", "philippe"):
            for v, d in D.items():
                p = d.get("programmes", {}).get(c)
                if not p:
                    continue
                e = p["effets"]
                hs = sorted(e)
                L.append(f"| {v} | {c} | " + " / ".join(fmt(e[h]["pib_pct"]) for h in hs) + " | "
                         + " / ".join(fmt(e[h]["chomage_pt"]) for h in hs) + " | "
                         + " / ".join(f"{e[h]['emploi_k']:+.0f}" for h in hs) + " | "
                         + " / ".join(fmt(e[h]["dette_pt"], 1) for h in hs) + " |")
        L.append("")
    print("\n".join(L))


if __name__ == "__main__":
    main()
