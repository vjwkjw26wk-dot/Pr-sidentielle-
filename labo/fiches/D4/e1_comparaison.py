"""E1 — comparaison des configurations candidates (pE1 et sensibilités) à pC5 : référence R2 et règle d'or D, trois
programmes (Philippe en deux traductions), chocs standards ; R2 et RD pour les programmes. Usage : e1_comparaison.py nom conf..."""
import sys, os, pathlib, pickle
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
OUTD = pathlib.Path(__file__).parent / "resultats"; OUTD.mkdir(exist_ok=True)
alt = pickle.load(open(pathlib.Path(__file__).parents[1] / "D2" / "resultats" / "traduction_philippe_alt.pkl", "rb"))
nom, confs = sys.argv[1], sys.argv[2:]
refs, lignes = [], []
# les traductions chargent les environnements p5 (et réinitialisent les options globales) : à faire AVANT tout chargement
progs = dict(programmes()); progs["philippe_alt"] = P.programme(alt[0])
for conf in confs:
    env = G.Environnement.charger(conf, "part_constante")
    rapide = os.environ.get("E1_RAPIDE") == "1" and conf != confs[0]   # R2 et programmes seulement (sauf 1re config)
    for code in (("R2",) if rapide else ("R2", "RD")):
        r = G.simuler(env, G.regime_central(code, "centrale")); b = r["trajectoire"]
        for t in (2036, 2046):
            refs.append({"conf": conf, "regime": code, "annee": t, "PIB": b.pib[t], "dette": b.dette_pib[t], "chomage": b.chomage[t],
                         "inflation": 100 * np.log(b.pc[t] / b.pc[t - 1]), "Z_%PIB": 100 * b.supplement_demande_fermeture[t] / b.pib[t],
                         "effort": float(r["effort"].get(t, 0.0)),
                         "solde_ext": 100 * b.solde_exterieur[t] / b.pib_nominal[t], "residu": residu(b)[t], "residu_s12": residu_s12(b)[t]})
        for pn, pg in progs.items():
            if (code == "RD" or rapide) and pn not in ("melenchon", "le_pen", "philippe", "philippe_alt"):
                continue
            a = G.simuler(env, G.regime_central(code, "centrale"), pg, effort_impose=r["effort"], ref_traj=b)["trajectoire"]
            for t in (2036, 2046):
                x = indicateurs(a, b, t)
                x.update(emploi_marchand_k=float((a.emploi[t] - a.emploi_non_marchand[t]) - (b.emploi[t] - b.emploi_non_marchand[t])),
                         emploi_public_k=float(a.emploi_non_marchand[t] - b.emploi_non_marchand[t]),
                         residu_s12=float(residu_s12(a)[t]))
                lignes.append({"conf": conf, "regime": code, "variante": pn, "annee": t, **x})
        print(conf, code, "fait", flush=True)
        # écriture au fil de l'eau (13 déc. 2026 : une exécution longue interrompue avait tout perdu)
        pd.DataFrame(refs).to_csv(OUTD / f"{nom}_reference.csv", index=False)
        pd.DataFrame(lignes).to_csv(OUTD / f"{nom}_variantes.csv", index=False)
R_, V = pd.DataFrame(refs), pd.DataFrame(lignes)
R_.to_csv(OUTD / f"{nom}_reference.csv", index=False); V.to_csv(OUTD / f"{nom}_variantes.csv", index=False)
L = [f"# {nom}", "", "## Référence", "", R_.set_index(["regime", "annee", "conf"]).sort_index().round(2).to_markdown(), ""]
for code in ("R2", "RD"):
    for t in (2036, 2046):
        v = V[(V.annee == t) & (V.regime == code)].drop(columns=["annee", "regime"])
        L += [f"## Variantes {t} ({code})", "", v.set_index(["variante", "conf"]).sort_index().round(2).to_markdown(), ""]
(OUTD / f"{nom}.md").write_text("\n".join(L))
