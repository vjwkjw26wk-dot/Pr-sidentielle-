"""V8-01 (version 4.0) — Propagation des blocs de mesures, après corrections de l'audit V7.

Différences avec v404 :
- V7-T11 : chaque bloc reçoit les montants statiques microsimulés de SES mesures (somme des entrées par mesure de la
  campagne 1.0), et non ceux du programme complet (clé A) ;
- V7-T02 : le bloc « Économies » de Le Pen ne contient plus P03 ; P03 forme un bloc « Immigration (paquet M29) »
  traduit par M29 (population, population active, dépenses par usager, prestations) ;
- ordre de grandeur publié en euros constants et en points de PIB à prix de référence (V7-02).
Sortie : labo/fiches/V8/resultats/v801_blocs.csv
"""
import copy, pathlib, sys, time, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R), str(R / "labo" / "banc"), str(R / "tests"), str(R / "labo/fiches/V3"), str(R / "labo/fiches/V4")]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P
import banc
import v301_dynamique as V
from v404_mesures_programmes import BLOCS, chaine

OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(parents=True, exist_ok=True)
BLOCS = copy.deepcopy(BLOCS)
BLOCS["le_pen"] = {"Immigration (paquet M29, remplace P03)": ["P03"], "Économies (UE, État)": ["P04", "P05"],
                   **{k: v for k, v in BLOCS["le_pen"].items() if not k.startswith("Économies")}}


def statique_bloc(ns, ids):
    tot = {"impots": 0.0, "prestations": 0.0, "conso": 0.0}
    for i in ids:
        mm = (ns["OLD"].get(i) or {}).get("mesure_menages") or {}
        for k in tot:
            tot[k] += float(mm.get(k, 0.0))
    return tot


def traduire_bloc(ns, c, ids, nom, env_h):
    liste = [x for x in ns["liste"] if x[3] in ids and not (c == "le_pen" and x[3] == "P03")]
    trad = None
    if liste:
        ns["OLD"]["_bloc"] = {"mesure_menages": statique_bloc(ns, [x[3] for x in liste])}
        trad = ns["traduire"](liste, nom, ns["AUDIT_CENTRAL"], cle="_bloc")
    if c == "le_pen" and "P03" in ids:
        e = V.ecarts_m29(V.scenario_p03(**V.P03_M29), env_h)
        trad = {"nom": nom, "curseurs": {}, "ecarts": e, "mesure_menages": None} if trad is None else {**trad, "ecarts": V.fusionner_ecarts(trad["ecarts"], e)}
    return trad


def main(cands):
    t0 = time.time()
    f = OUT / "v801_blocs.csv"
    rows = [r for r in (pd.read_csv(f).to_dict("records") if f.exists() else []) if r["programme"] not in cands]
    env, env_h = G.Environnement.charger("p5", "part_constante"), G.Environnement.charger("p5", "historique")
    reg = G.regime("R2")
    ref = G.simuler(env, reg)
    b = ref["trajectoire"]
    for c in cands:
        ns = banc.espace_campagne_v12(c)
        ns["env_h"], ns["env"] = env_h, env
        for nom, ids in BLOCS[c].items():
            tr = traduire_bloc(ns, c, ids, f"v801_{c}_{len(rows)}", env_h)
            a = G.evaluer(env, reg, P.programme(tr), ref=ref)["variante"]["trajectoire"]
            for t in (2027, 2031, 2036, 2046):
                d = {"programme": c, "bloc": nom, "annee": t, **chaine(a, b, t)}
                d["dette_Md2024"] = float((a.dette_pib[t] * a.pib_nominal[t] - b.dette_pib[t] * b.pib_nominal[t]) / 100 / 1e3
                                          / (b.pc[t] / b.pc[2024]))
                d["dette_pt_prix_ref"] = float(100 * (a.dette_pib[t] * a.pib_nominal[t] / 100) / (b.pib_nominal[t] * a.pib[t] / b.pib[t])
                                               - b.dette_pib[t])
                rows.append(d)
            print(f"[{time.time() - t0:5.0f} s] {c} — {nom}", flush=True)
            pd.DataFrame(rows).to_csv(f, index=False)
        # programme complet (traduction de campagne, P03 → M29)
        trad, _ = V.traduire_capture(c, env, env_h)
        a = G.evaluer(env, reg, P.programme(trad), ref=ref)["variante"]["trajectoire"]
        for t in (2027, 2031, 2036, 2046):
            rows.append({"programme": c, "bloc": "Programme complet", "annee": t, **chaine(a, b, t)})
        pd.DataFrame(rows).to_csv(f, index=False)
        print(f"[{time.time() - t0:5.0f} s] {c} — complet", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or ["melenchon", "le_pen", "philippe"])
