"""Confrontation du modèle aux cibles externes (labo/confrontation/cibles.yaml).

Analogues calculés à partir des résultats du banc d'essai (multiplicateurs) et des campagnes du laboratoire :
  - Mésange 2017 : investissement public, cotisations employeurs, population active (+1 %) ;
  - COR 2026 et Insee : sensibilité de la population active et des dépenses de retraite (% PIB) au solde migratoire.
Usage : python3 labo/confrontation/confronter.py [labo/banc/resultats/<x>.json] → labo/confrontation/ecarts.md
"""
import json
import pathlib
import sys

import pandas as pd
import yaml

R = pathlib.Path(__file__).resolve().parents[2]
C = {c["id"]: c for c in yaml.safe_load(open(R / "labo" / "confrontation" / "cibles.yaml"))["cibles"]}


def lignes_mesange(banc: dict):
    """Multiplicateurs : le choc du banc (16 Md€ ≈ 0,5 pt de PIB) est ramené à 1 pt de PIB (multiplicateur)."""
    out = []
    for choc, cle in (("investissement_public", "mesange2017_investissement_public"),
                      ("cotisations_employeurs", "mesange2017_cotisations_employeurs")):
        cib = C[cle]["valeur"]["pib_pct"]
        for h in (1, 5, 10):
            m = banc["chocs"][choc][str(2027 + h)]["multiplicateur"]
            out.append({"cible": cle, "horizon": h, "modele": round(m, 2), "reference": cib[h],
                        "ecart": round(m - cib[h], 2)})
    return out


def lignes_absorption():
    f = R / "labo" / "fiches" / "IMM" / "resultats" / "test_absorption.csv"
    if not f.exists():
        return []
    d = pd.read_csv(f)
    d = d[(d.regime == "principal") & (d.choc.str.startswith("palier"))].set_index("annee")
    cib = C["mesange2017_population_active"]["valeur"]
    pa_pct = 500 / 30_500 * 100                     # choc de 500 000 actifs ≈ 1,64 % de la population active
    out = []
    for h, t in ((1, 2029), (5, 2033 if 2033 in d.index else 2031), (18, 2046)):
        if t in d.index:
            ref = cib["pib_pct"].get(h, cib["pib_pct"].get("LT"))
            out.append({"cible": "mesange2017_population_active (PIB pour −1 % d'actifs)", "horizon": h,
                        "modele": round(-d.pib_pct[t] / pa_pct, 2), "reference": ref, "ecart": round(-d.pib_pct[t] / pa_pct - ref, 2)})
    return out


def main():
    f = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else R / "labo" / "reference" / "indicateurs.json"
    banc = json.loads(f.read_text())
    rows = lignes_mesange(banc) + lignes_absorption()
    d = pd.DataFrame(rows)
    txt = "# Écarts du modèle aux cibles externes\n\nRésultats : " + str(f.relative_to(R)) + "\n\n" + d.to_markdown(index=False) + "\n"
    (R / "labo" / "confrontation" / "ecarts.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
