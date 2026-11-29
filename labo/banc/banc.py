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
# refonte v2 : batterie étendue (mandat du 29/11/2026) — chocs fiscaux et structurels sans coût ex ante comparable
CHOCS_ETENDUS = {
    "tva_+2pt": ({"tva": 2.0}, 2 * 8.2),
    "smic_+5pct": ({"smic": 5.0}, None),
    "age_legal_65": ({"age_legal": 65}, None),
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


def espace_campagne_v12(cand):
    """Exécute le préambule de phase9/campagne_v12.py (jusqu'aux traductions) pour un candidat et renvoie son espace de
    noms (fonction `traduire`, constantes AUDIT_V10 / AUDIT_CENTRAL, liste des mesures). None si le code est antérieur
    à la v1.1 (pas de dictionnaire AUDIT)."""
    f = R / "phase9" / "campagne_v12.py"
    if not f.exists():
        return None
    src = f.read_text()
    src = src[:src.index("# --- traductions")].replace("cand = sys.argv[1]", f"cand = {cand!r}")
    ns = {"__file__": str(f), "__name__": "campagne_v12_banc"}
    exec(compile(src, str(f), "exec"), ns)
    return ns


def traduction_v10_historique(c, env, env_h):
    import m27_corpus as C
    cache = R / "labo" / "banc" / "cache" / f"traduction_A_{c}_{env_h.empreinte()}.pkl"
    if cache.exists():
        trad = pickle.load(open(cache, "rb"))
    else:
        liste, _ = C.mesures(c, env.reference, "conforme")
        trad = P.traduire([x[:3] for x in liste], env_h, f"{c}_A", microsimulation="calcul")
        cache.parent.mkdir(parents=True, exist_ok=True)
        pickle.dump(trad, open(cache, "wb"))
    return trad, pickle.load(open(R / "phase7" / "resultats" / f"{c}.pkl", "rb"))["resultats"]["A"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--etiquette", required=True)
    ap.add_argument("--sortie", default=None)
    ap.add_argument("--option", default=None)
    ap.add_argument("--sans-programmes", action="store_true")
    ap.add_argument("--conf", default="p4", help="configuration de l'environnement : p4 (v1.2) ou p5 (refonte v2)")
    ap.add_argument("--monetaire", default=None, help="régime monétaire (bce) ; p5x : bce par défaut")
    ap.add_argument("--etendu", action="store_true", help="chocs étendus (TVA, SMIC, âge, population active, migrations)")
    ap.add_argument("--version", default="v12", choices=["v10", "v12"],
                    help="traductions des programmes : v1.0 (AUDIT désactivé) ou v1.2 (AUDIT central)")
    a = ap.parse_args()
    t0 = time.time()
    env = G.Environnement.charger(a.conf, "part_constante")
    env_h = G.Environnement.charger(a.conf, "historique")
    opt = None
    if a.option:
        spec = importlib.util.spec_from_file_location("option_banc", a.option)
        opt = importlib.util.module_from_spec(spec); spec.loader.exec_module(opt)
        if hasattr(opt, "preparer"):
            opt.preparer(env, env_h)
    reg = G.regime("R2", **({"monetaire": a.monetaire or "bce"} if (a.monetaire or a.conf in ("p5x", "p5x_cap")) else {}))
    res = {"etiquette": a.etiquette, "configuration": a.conf, "version_traductions": a.version, "empreintes": empreintes(), "environnement": env.empreinte(),
           "option": a.option, "regime": reg.description()}
    ref = G.simuler(env, reg)
    b = ref["trajectoire"]
    res["reference"] = indicateurs_reference(b)
    print(f"référence {time.time() - t0:.0f} s", flush=True)

    res["chocs"] = {}
    chocs = {**CHOCS, **(CHOCS_ETENDUS if a.etendu else {})}
    for nom, (cur, cout) in chocs.items():
        # chocs étendus avec mesures des ménages (TVA) : effet statique sur l'IR et les prestations nul, pas d'ajustement
        # de consommation par décile (M14) — le banc mesure la réponse macroéconomique
        stat = {"impot_revenu_M€": 0.0, "prestations_versees_M€": 0.0, "ajustement_conso_M€": 0.0} if nom in CHOCS_ETENDUS else None
        tr = P.traduire(cur, env_h, nom, microsimulation="reprise", statique=stat, debuts={k: 2028 for k in cur})
        e = G.evaluer(env, reg, P.programme(tr), ref=ref)
        av = e["variante"]["trajectoire"]
        part = 0.005 if cout is None else cout * 1e3 / float(b.pib_nominal[2025])
        d = ecarts(av, b, [2027 + h for h in HORIZONS_CHOC])
        for h in HORIZONS_CHOC:
            d[str(2027 + h)]["Z_pt_pib"] = float(100 * (av.supplement_demande_fermeture[2027 + h] - b.supplement_demande_fermeture[2027 + h]) / b.pib_nominal[2027 + h])
        for h in HORIZONS_CHOC:
            d[str(2027 + h)]["multiplicateur"] = float((av.pib[2027 + h] / b.pib[2027 + h] - 1) / part)
        res["chocs"][nom] = d
        print(f"choc {nom} {time.time() - t0:.0f} s", flush=True)

    if a.etendu:
        import m30_population_active as M30
        idx = list(b.index)
        def prog_pa(mod, ex):                                   # −1 % de population active, permanent dès 2028
            M30.poser(ex, "autres", {t: (-0.01 * float(ex.population_active[t]) if t >= 2028 else 0.0) for t in idx})
        pop_smi = M30.population_variante_insee("15_smi_haut")  # solde migratoire Insee haut (+80 000 / an)
        dep_smi = M30.depenses_usagers(pop_smi, [t for t in idx if t >= 2026]).sum(axis=1)
        def prog_smi(mod, ex):
            M30.poser(ex, "demographie", M30.delta_demographique(pop_smi, idx, ex.population_active))
            if a.conf == "p5":                                   # refonte v2 : dépenses d'éducation et de santé par usager
                M30.appliquer_depenses(mod, ex, env, dep_smi)
        for nom, f in (("population_active_-1pct", prog_pa), ("solde_migratoire_haut_insee", prog_smi)):
            e = G.evaluer(env, reg, G.Programme(nom, f), ref=ref)
            av = e["variante"]["trajectoire"]
            d = ecarts(av, b, [2027 + h for h in HORIZONS_CHOC])
            for h in HORIZONS_CHOC:
                t = 2027 + h
                d[str(t)]["population_active_k"] = float(av.population_active[t] - b.population_active[t]) if "population_active" in av else None
                d[str(t)]["Z_pt_pib"] = float(100 * (av.supplement_demande_fermeture[t] - b.supplement_demande_fermeture[t]) / b.pib_nominal[t])
            res["chocs"][nom] = d
            print(f"choc {nom} {time.time() - t0:.0f} s", flush=True)

    if not a.sans_programmes:
        res["programmes"] = {}
        for c in CANDIDATS:
            ns = espace_campagne_v12(c)
            if ns is None:                      # code antérieur à la v1.1 (gel v1.0) : traduction de phase7/campagne.py
                trad, enr = traduction_v10_historique(c, env, env_h)
            else:
                aud = ns["AUDIT_V10"] if a.version == "v10" else ns["AUDIT_CENTRAL"]
                ns["env_h"], ns["env"] = env_h, env          # refonte v2 : traductions dans la configuration testée
                trad = ns["traduire"](ns["liste"], f"{c}_banc_{a.version}", aud)
                f = R / ("phase7" if a.version == "v10" else "phase9") / "resultats" / f"{c}.pkl"
                enr = pickle.load(open(f, "rb"))["resultats"]["A"] if f.exists() else None
            e = G.evaluer(env, reg, P.programme(trad), ref=ref)
            annees = [DEBUT_PROG + h for h in HORIZONS_PROG]
            rc = {"effets": ecarts(e["variante"]["trajectoire"], b, annees)}
            if isinstance(enr, pd.DataFrame) and "PIB (%)" in enr:
                rc["ecart_campagne_enregistree"] = float(max(abs(e["ecart"]["PIB (%)"][t] - enr["PIB (%)"][t]) +
                                                            abs(e["ecart"]["dette (pt PIB)"][t] - enr["dette (pt PIB)"][t])
                                                            for t in annees))
                rc["campagne_enregistree"] = "phase7 (v1.0)" if a.version == "v10" else "phase9 (v1.2)"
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
