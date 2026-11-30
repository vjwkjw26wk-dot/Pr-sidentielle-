"""V4-04 — Propagation des mesures structurantes de chaque programme (p5, R2 figé, lecture A v1.2).

Les mesures de chaque programme sont regroupées en blocs économiquement homogènes ; chaque bloc est simulé SEUL, et le
programme complet est comparé à la somme des blocs (interactions). Pour chaque bloc, la chaîne de transmission est
décrite par : variation des dépenses et des recettes publiques (ex post, Md€), solde, PIB, emploi, salaire réel, prix,
revenu disponible réel, consommation, investissement, dette — à 2027 (première année), 2031 et 2036.
Sortie : labo/fiches/V4/resultats/v404_blocs.csv
"""
import pathlib, sys, time, warnings
warnings.filterwarnings("ignore")
R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R), str(R / "labo" / "banc"), str(R / "tests")]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P
import banc

OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(parents=True, exist_ok=True)
BLOCS = {
    "melenchon": {
        "Fiscalité des ménages et du patrimoine": ["L01", "L02", "L03", "L04", "L05"],
        "Fiscalité des entreprises et de la finance": ["L06", "L07", "L08", "L09", "L10", "L13", "L14", "L15", "L16"],
        "Cotisations et protection sociale": ["L11"],
        "SMIC et point d'indice": ["L20", "L24"],
        "Transferts et assurance chômage": ["L21", "L23", "L35"],
        "Dépenses et investissement publics": ["L22", "L26", "L27", "L28", "L29", "L30", "L31", "L32", "L33"],
        "Retraite à 62 ans": ["L34"]},
    "le_pen": {
        "Économies (immigration, UE, État)": ["P03", "P04", "P05"],
        "Retraite à 62 ans (carrières longues)": ["P08"],
        "TVA sur l'énergie": ["P10"],
        "Familles et autres transferts": ["P11", "P12", "P13"]},
    "philippe": {
        "Emploi public −250 000": ["H03"],
        "Retraite à 65 ans": ["H05"],
        "Durée du travail 37 h": ["H06"],
        "RSA (effectifs)": ["H08"],
        "Bascule impôts de production / cotisations": ["H11"],
        "Investissement public": ["H12"]},
}


def chaine(a, b, t):
    lg = lambda x, y: float(100 * np.log(x / y))  # noqa: E731
    return {"depenses_Md": float((a.depenses[t] - b.depenses[t]) / 1e3), "recettes_Md": float((a.recettes[t] - b.recettes[t]) / 1e3),
            "solde_pt": float(a.solde_pib[t] - b.solde_pib[t]), "PIB_pct": lg(a.pib[t], b.pib[t]),
            "emploi_k": float(a.emploi[t] - b.emploi[t]), "chomage_pt": float(a.chomage[t] - b.chomage[t]),
            "salaire_reel_pct": lg(a.salaire[t] / a.pc[t], b.salaire[t] / b.pc[t]), "prix_pct": lg(a.pc[t], b.pc[t]),
            "rdb_reel_pct": lg(a.rdb[t] / a.pc[t], b.rdb[t] / b.pc[t]), "conso_pct": lg(a.c[t], b.c[t]),
            "fbcf_pct": lg(a.fbcf[t], b.fbcf[t]), "dette_pt": float(a.dette_pib[t] - b.dette_pib[t]),
            "interets_pt": float(100 * (a.interets[t] / a.pib_nominal[t] - b.interets[t] / b.pib_nominal[t]))}


def main():
    t0 = time.time()
    rows = []
    for c, blocs in BLOCS.items():
        ns = banc.espace_campagne_v12(c)
        env, env_h = G.Environnement.charger("p5", "part_constante"), G.Environnement.charger("p5", "historique")
        ns["env_h"], ns["env"] = env_h, env
        reg = G.regime("R2")
        ref = G.simuler(env, reg)
        b = ref["trajectoire"]
        liste = ns["liste"]
        groupes = {**blocs, "Programme complet": [x[3] for x in liste]}
        for nom, ids in groupes.items():
            sous = [x for x in liste if x[3] in ids]
            tr = ns["traduire"](sous, f"v404_{c}_{len(rows)}", ns["AUDIT_CENTRAL"])
            a = G.evaluer(env, reg, P.programme(tr), ref=ref)["variante"]["trajectoire"]
            for t in (2027, 2031, 2036):
                rows.append({"programme": c, "bloc": nom, "annee": t, **chaine(a, b, t)})
            print(f"[{time.time() - t0:5.0f} s] {c} — {nom}", flush=True)
            pd.DataFrame(rows).to_csv(OUT / "v404_blocs.csv", index=False)


if __name__ == "__main__":
    main()
