"""Compare deux résultats du banc d'essai (référence, candidat) et écrit un rapport Markdown avec les seuils d'alerte
de labo/REGLES.md §5.

Usage : python3 labo/banc/comparer.py labo/reference/indicateurs.json labo/banc/resultats/exp_X.json [--sortie f.md]
"""
from __future__ import annotations

import argparse
import json
import pathlib

SEUILS_REF = {"pib": ("rel", 0.2), "chomage": ("abs", 0.1), "solde_pib": ("abs", 0.1), "dette_pib": ("abs", 1.0),
              "inflation_c": ("abs", 0.1), "emploi": ("rel", 0.2), "pib_nominal": ("rel", 0.2)}
SEUILS_EFFET = {"pib_pct": 0.1, "chomage_pt": 0.05, "solde_pt": 0.05, "dette_pt": 0.5, "multiplicateur": 0.05,
                "emploi_k": 20.0, "prix_pct": 0.1}


def _ligne(*c):
    return "| " + " | ".join(str(x) for x in c) + " |"


def comparer(a: dict, b: dict) -> tuple[str, int, float]:
    L, alertes, ecart_max = [], 0, 0.0
    L.append(f"# Banc d'essai : {b['etiquette']} contre {a['etiquette']}\n")
    L.append(_ligne("", "référence", "candidat"))
    L.append(_ligne("---", "---", "---"))
    for k in ("commit", "branche", "code_src", "donnees", "date"):
        L.append(_ligne(k, a["empreintes"].get(k), b["empreintes"].get(k)))
    L.append(_ligne("environnement", a.get("environnement"), b.get("environnement")))
    L.append(_ligne("option", a.get("option"), b.get("option")))
    L.append("\n## 1. Trajectoire de référence\n")
    L.append(_ligne("année", "indicateur", "référence", "candidat", "écart", "alerte"))
    L.append(_ligne(*["---"] * 6))
    for t, d in a["reference"].items():
        for k, v in d.items():
            w = b["reference"].get(t, {}).get(k)
            if w is None:
                continue
            mode, s = SEUILS_REF.get(k, ("abs", 0.1))
            e = (100 * (w / v - 1)) if mode == "rel" and v else (w - v)
            ecart_max = max(ecart_max, abs(w - v))
            al = abs(e) > s
            alertes += al
            L.append(_ligne(t, k, f"{v:.4g}", f"{w:.4g}", f"{e:+.3f}{' %' if mode == 'rel' else ''}", "**oui**" if al else ""))
    for bloc, titre in (("chocs", "2. Chocs standard"), ("programmes", "3. Programmes (lecture A)"),
                        ("supplementaires", "4. Scénarios supplémentaires")):
        if bloc not in a and bloc not in b:
            continue
        L.append(f"\n## {titre}\n")
        L.append(_ligne("simulation", "année", "indicateur", "référence", "candidat", "écart", "alerte"))
        L.append(_ligne(*["---"] * 7))
        for nom in sorted(set(a.get(bloc, {})) | set(b.get(bloc, {}))):
            da, db = a.get(bloc, {}).get(nom), b.get(bloc, {}).get(nom)
            da = (da or {}).get("effets", da) if bloc == "programmes" else da
            db = (db or {}).get("effets", db) if bloc == "programmes" else db
            if da is None or db is None:
                L.append(_ligne(nom, "", "", "absent" if da is None else "", "absent" if db is None else "", "", ""))
                continue
            for t in da:
                for k, v in da[t].items():
                    w = db.get(t, {}).get(k)
                    if w is None:
                        continue
                    e = w - v
                    ecart_max = max(ecart_max, abs(e))
                    al = abs(e) > SEUILS_EFFET.get(k, 0.1)
                    alertes += al
                    if al or k in ("pib_pct", "dette_pt", "multiplicateur"):
                        L.append(_ligne(nom, t, k, f"{v:+.3f}", f"{w:+.3f}", f"{e:+.3f}", "**oui**" if al else ""))
    if "programmes" in b:
        L.append("\n## Reproductibilité des campagnes enregistrées\n")
        for c, d in b["programmes"].items():
            k = "ecart_campagne_enregistree" if "ecart_campagne_enregistree" in d else "ecart_campagne_v10"
            if k in d:
                L.append(f"- {c} : écart maximal à la campagne enregistrée {d.get('campagne_enregistree', 'phase7 (v1.0)')} "
                         f"(PIB + dette, 5/10/20 ans) = {d[k]:.2e}")
    L.append(f"\n**Alertes : {alertes}** ; écart absolu maximal : {ecart_max:.3e}.")
    return "\n".join(L) + "\n", alertes, ecart_max


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("reference"); ap.add_argument("candidat"); ap.add_argument("--sortie")
    x = ap.parse_args()
    txt, n, m = comparer(json.loads(pathlib.Path(x.reference).read_text()), json.loads(pathlib.Path(x.candidat).read_text()))
    if x.sortie:
        pathlib.Path(x.sortie).write_text(txt)
    print(txt)
