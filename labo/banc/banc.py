"""Banc d'essai du laboratoire : batterie fixe de simulations et indicateurs, pour comparer une version du modèle
(branche courante, éventuellement avec une option) à la version de référence.

Batterie (environnement p4 / part constante, régime principal R2 figé, taux exogènes, paramètres centraux) :
  1. trajectoire de référence : niveaux en 2026, 2031, 2036, 2046 ;
  2. chocs budgétaires standard (≈ 0,5 pt de PIB, permanents dès 2028) : effets à 1, 5, 10 et 19 ans ;
  3. programmes des trois candidats, lecture A, réévalués à partir des traductions enregistrées de la campagne
     v1.0 (phase7/resultats/*.pkl) : effets à 5, 10, 20 ans — et écart à la campagne enregistrée (reproductibilité) ;
  4. scénarios démographiques (solde migratoire Insee 2026 bas / haut / nul) si le module m29 est disponible.

Usage :
    python3 labo/banc/banc.py --etiquette reference-v1.0 [--sortie labo/reference/indicateurs.json]
    python3 labo/banc/banc.py --etiquette exp/IMM-01 --option labo/fiches/IMM-01/option.py
`--option` : fichier Python définissant `preparer(env_pc, env_hist)` (active l'option sur les environnements) et/ou
`programmes_supplementaires(env_pc, env_hist) -> {nom: Programme}` (scénarios propres à l'évolution testée).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import pathlib
import pickle
import subprocess
import sys
import time
import warnings

warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / "src"), str(R)]
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import m23_regimes as G  # noqa: E402
import m25_programmes as P  # noqa: E402

ANNEES_REF = (2026, 2031, 2036, 2046)
HORIZONS_CHOC = (1, 5, 10, 19)
HORIZONS_PROG = (5, 10, 20)
DEBUT_PROG = 2026
MD = 16.0
CHOCS = {  # curseur, valeur, coût ex ante (Md€) — sous-ensemble sans microsimulation de phase7/multiplicateurs.py
    "conso_publique": ({"autres_depenses": MD}, MD),
    "investissement_public": ({"investissement_public": MD}, MD),
    "transferts_menages": ({"transferts_menages": 0.5}, None),
    "cotisations_employeurs": ({"cotisations_employeurs": -MD}, MD),
    "impots_production": ({"impots_production": -MD}, MD),
}
CANDIDATS = ("melenchon", "le_pen", "philippe")
COLS_REF = {"pib": "PIB (Md€ 2014, vol.)", "pib_nominal": "PIB nominal", "chomage": "chômage (%)", "emploi": "emploi",
            "solde_pib": "solde (pt PIB)", "dette_pib": "dette (pt PIB)"}


def empreintes() -> dict:
    def git(*a):
        try:
            return subprocess.check_output(["git", "-C", str(R), *a], text=True).strip()
        except Exception:  # noqa: BLE001
            return "?"
    code = hashlib.sha256()
    for f in sorted((R / "src").glob("*.py")):
        code.update(f.read_bytes())
    reg = json.loads((R / "data" / "raw" / "_registre.json").read_text())
    donnees = hashlib.sha256(json.dumps({k: v["sha256"] for k, v in sorted(reg.items())}).encode()).hexdigest()
    return {"commit": git("rev-parse", "--short", "HEAD"), "branche": git("rev-parse", "--abbrev-ref", "HEAD"),
            "modifie": bool(git("status", "--porcelain", "src")), "code_src": code.hexdigest()[:12],
            "donnees": donnees[:12], "date": dt.datetime.now().isoformat(timespec="seconds")}


def indicateurs_reference(tr: pd.DataFrame) -> dict:
    out = {}
    for t in ANNEES_REF:
        d = {k: float(tr[k][t]) for k in COLS_REF if k in tr}
        d["inflation_c"] = float(100 * (tr.pc[t] / tr.pc[t - 1] - 1))
        out[str(t)] = d
    return out


def ecarts(a: pd.DataFrame, b: pd.DataFrame, annees) -> dict:
    return {str(t): {"pib_pct": float(100 * np.log(a.pib[t] / b.pib[t])), "emploi_k": float(a.emploi[t] - b.emploi[t]),
                     "chomage_pt": float(a.chomage[t] - b.chomage[t]), "prix_pct": float(100 * np.log(a.pc[t] / b.pc[t])),
                     "solde_pt": float(a.solde_pib[t] - b.solde_pib[t]), "dette_pt": float(a.dette_pib[t] - b.dette_pib[t])}
            for t in annees}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--etiquette", required=True)
    ap.add_argument("--sortie", default=None)
    ap.add_argument("--option", default=None)
    ap.add_argument("--sans-programmes", action="store_true")
    a = ap.parse_args()
    t0 = time.time()
    env = G.Environnement.charger("p4", "part_constante")
    env_h = G.Environnement.charger("p4", "historique")
    opt = None
    if a.option:
        spec = importlib.util.spec_from_file_location("option_banc", a.option)
        opt = importlib.util.module_from_spec(spec); spec.loader.exec_module(opt)
        if hasattr(opt, "preparer"):
            opt.preparer(env, env_h)
    reg = G.regime("R2")
    res = {"etiquette": a.etiquette, "empreintes": empreintes(), "environnement": env.empreinte(),
           "option": a.option, "regime": reg.description()}
    ref = G.simuler(env, reg)
    b = ref["trajectoire"]
    res["reference"] = indicateurs_reference(b)
    print(f"référence {time.time() - t0:.0f} s", flush=True)

    res["chocs"] = {}
    for nom, (cur, cout) in CHOCS.items():
        tr = P.traduire(cur, env_h, nom, microsimulation="reprise", statique=None, debuts={k: 2028 for k in cur})
        e = G.evaluer(env, reg, P.programme(tr), ref=ref)
        av = e["variante"]["trajectoire"]
        part = 0.005 if cout is None else cout * 1e3 / float(b.pib_nominal[2025])
        d = ecarts(av, b, [2027 + h for h in HORIZONS_CHOC])
        for h in HORIZONS_CHOC:
            d[str(2027 + h)]["multiplicateur"] = float((av.pib[2027 + h] / b.pib[2027 + h] - 1) / part)
        res["chocs"][nom] = d
        print(f"choc {nom} {time.time() - t0:.0f} s", flush=True)

    if not a.sans_programmes:
        res["programmes"] = {}
        for c in CANDIDATS:
            f = R / "phase7" / "resultats" / f"{c}.pkl"
            if not f.exists():
                continue
            d = pickle.load(open(f, "rb"))
            cache = R / "labo" / "banc" / "cache" / f"traduction_A_{c}_{env_h.empreinte()}.pkl"
            if cache.exists():
                trad = pickle.load(open(cache, "rb"))
            else:      # traduction de la lecture A comme dans phase7/campagne.py (microsimulation OpenFisca calculée)
                import m27_corpus as C
                liste, _ = C.mesures(c, env.reference, "conforme")
                trad = P.traduire([x[:3] for x in liste], env_h, f"{c}_A", microsimulation="calcul")
                cache.parent.mkdir(parents=True, exist_ok=True)
                pickle.dump(trad, open(cache, "wb"))
            e = G.evaluer(env, reg, P.programme(trad), ref=ref)
            annees = [DEBUT_PROG + h for h in HORIZONS_PROG]
            rc = {"effets": ecarts(e["variante"]["trajectoire"], b, annees)}
            enr = d["resultats"]["A"]
            if isinstance(enr, pd.DataFrame) and "PIB (%)" in enr:
                rc["ecart_campagne_v10"] = float(max(abs(e["ecart"]["PIB (%)"][t] - enr["PIB (%)"][t]) +
                                                     abs(e["ecart"]["dette (pt PIB)"][t] - enr["dette (pt PIB)"][t])
                                                     for t in annees))
            res["programmes"][c] = rc
            print(f"programme {c} {time.time() - t0:.0f} s", flush=True)

    if opt is not None and hasattr(opt, "programmes_supplementaires"):
        res["supplementaires"] = {}
        for nom, prog in opt.programmes_supplementaires(env, env_h).items():
            e = G.evaluer(env, reg, prog, ref=ref)
            res["supplementaires"][nom] = ecarts(e["variante"]["trajectoire"], b, [2031, 2036, 2046])
            print(f"supplémentaire {nom} {time.time() - t0:.0f} s", flush=True)

    res["duree_s"] = round(time.time() - t0)
    sortie = pathlib.Path(a.sortie) if a.sortie else R / "labo" / "banc" / "resultats" / (
        a.etiquette.replace("/", "_") + ".json")
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print("écrit", sortie, res["duree_s"], "s")


if __name__ == "__main__":
    main()
