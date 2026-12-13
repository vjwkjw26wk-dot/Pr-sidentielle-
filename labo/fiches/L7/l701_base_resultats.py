"""Lot 7 — base de résultats consolidée du simulateur (source unique du rapport et de la présentation).
Lit les sorties des chaînes de calcul d'une configuration et écrit dans livrables/base/ :
  programmes_trajectoires.csv : écarts annuels des trois programmes à la référence (R2), indicateurs principaux ;
  programmes_synthese.csv     : tableau 2030/2036/2046 par programme et régime (comparaison e1) ;
  distribution.csv            : déciles (statique, indirect, services, total) par programme et horizon ;
  mesures.csv                 : 23 mesures élémentaires (coût net, CAP, MVPF, effets, déciles) ;
  pareto_*.csv                : fronts et combinaisons sous contrainte de dette ;
  leviers.csv, immigration.csv, audit_travail.csv : leviers du lot 3 et audits du lot 6 ;
  reference.csv               : compte de référence (niveaux).
Usage : l701_base_resultats.py [conf]"""
import sys, pathlib, pickle, shutil
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(RAC / "labo" / "fiches" / "C")]
import numpy as np, pandas as pd
conf = sys.argv[1] if len(sys.argv) > 1 else "pG2"
F = RAC / "labo" / "fiches"
OUT = RAC / "livrables" / "base" / conf; OUT.mkdir(parents=True, exist_ok=True)
journal = []


def copier(src, dst):
    if src.exists():
        shutil.copy(src, OUT / dst); journal.append(f"{dst} <- {src.relative_to(RAC)}")
    else:
        journal.append(f"ABSENT : {src.relative_to(RAC)}")


# trajectoires annuelles des programmes (R2 central)
ct = "pG2" if conf == "pG2b" else conf          # pG2b : variante β des mesures seulement ; trajectoires de pG2
T = pickle.load(open(F / "D8" / "resultats" / f"d8_traj_{ct}.pkl", "rb"))
b = T[(ct, "reference")]
lg = lambda x, y: 100 * np.log(x / y)  # noqa: E731
rows = []
for pn in ("melenchon", "le_pen", "philippe"):
    a = T[(ct, pn)]
    for t in a.index:
        if t < 2025:
            continue
        rows.append({"programme": pn, "annee": int(t), "PIB_%": lg(a.pib[t], b.pib[t]), "emploi_k": a.emploi[t] - b.emploi[t],
                     "chomage_pt": a.chomage[t] - b.chomage[t], "prix_%": lg(a.pc[t], b.pc[t]),
                     "rdb_reel_%": lg(a.rdb[t] / a.pc[t], b.rdb[t] / b.pc[t]), "dette_pt": a.dette_pib[t] - b.dette_pib[t],
                     "solde_pt": a.solde_pib[t] - b.solde_pib[t], "salaire_reel_%": lg(a.salaire[t] / a.pc[t], b.salaire[t] / b.pc[t]),
                     "emploi_public_k": a.emploi_non_marchand[t] - b.emploi_non_marchand[t],
                     "solde_ext_pt": 100 * (a.solde_exterieur[t] / a.pib_nominal[t] - b.solde_exterieur[t] / b.pib_nominal[t])})
pd.DataFrame(rows).to_csv(OUT / "programmes_trajectoires.csv", index=False)
b[[c for c in ("pib", "pib_nominal", "emploi", "chomage", "pc", "rdb", "dette_pib", "solde_pib", "solde_exterieur",
               "taux_apparent") if c in b]].loc[2019:].to_csv(OUT / "reference.csv")
journal.append(f"programmes_trajectoires.csv, reference.csv <- d8_traj_{conf}.pkl")
R4 = F / "D4" / "resultats"
eP = sorted(R4.glob("e*_variantes.csv"), key=lambda p: p.stat().st_mtime)
for p in eP[::-1]:
    d = pd.read_csv(p)
    if (d.conf == conf).any():
        d[d.conf == conf].to_csv(OUT / "programmes_synthese.csv", index=False); journal.append(f"programmes_synthese.csv <- {p.name}"); break
copier(F / "L4" / "resultats" / f"l403_distribution_{conf}.csv", "distribution.csv")
copier(F / "L4" / "resultats" / f"l403_coherence_{conf}.csv", "distribution_coherence.csv")
for n in ("mvpf", "deciles_2036", "fronts", "pareto5", "cibles", "frequence_front"):
    copier(F / "L6" / "resultats" / f"l602_{n}_{conf}.csv", f"mesures_{n}.csv" if n in ("mvpf", "deciles_2036") else f"pareto_{n}.csv")
copier(F / "L6" / "resultats" / f"l603_additivite_{conf}.csv", "pareto_additivite.csv")
copier(F / "L6" / "resultats" / "l605_audit_travail.csv", "audit_travail.csv")
copier(F / "L3" / "resultats" / f"l305_leviers_{conf}.csv", "leviers.csv")
copier(F / "L3" / "resultats" / f"l307_immigration_cap_{conf}.csv", "immigration.csv")
copier(F / "L5" / "resultats" / "l5_emulateur_v3.csv", "incertitude_emulateur.csv")
copier(F / "L6" / "resultats" / f"l603_additivite_cibles_{conf}.csv", "pareto_combinaisons_jointes.csv")
copier(RAC / "labo/fiches/L8/resultats" / f"l802_decomposition_dette_{ct}.csv", "dette_decomposition.csv")
copier(RAC / "labo/fiches/L8/resultats" / f"l803_par_habitant_{ct}.csv", "par_habitant.csv")
copier(RAC / "labo/fiches/L8/resultats" / "l801_reference_alternative.csv", "reference_alternative.csv")
copier(RAC / "labo/fiches/L8/resultats" / "l804_commerce.csv", "commerce_sensibilite.csv")
copier(F / "L5" / "resultats" / "l5_v3_decomposition.csv", "incertitude_decomposition_central.csv")
# sensibilités de l'écart de dette 2046 (variantes une à une, R2) : e1 eP/eQ/eS
if ct == "pG2":
    Vs = pd.concat([pd.read_csv(R4 / f"e{x}_variantes.csv") for x in "PQS"])
    Vs = Vs[(Vs.regime == "R2") & (Vs.annee == 2046) & Vs.variante.isin(["melenchon", "le_pen", "philippe"])].drop_duplicates(["conf", "variante"], keep="last")
    Ps = Vs.pivot(index="conf", columns="variante", values="dette_pt")
    LIBS = {"pG2_r10": "ρ = 0,10", "pG2_r35": "ρ = 0,35", "pG2_b": "β = 0,044", "pG2_phi0": "φ = 0", "pG2_zf": "Z 60/40",
            "pG2_kbas": "M44 bas", "pG2_khaut": "M44 haut", "pG2_comb2": "élasticités commerce basses", "pG2_comh2": "élasticités commerce hautes"}
    Sx = (Ps - Ps.loc["pG2"]).reindex(list(LIBS)).rename(index=LIBS).reset_index().rename(columns={"conf": "hypothese"})
    Sx.to_csv(OUT / "sensibilites_dette_2046.csv", index=False); journal.append("sensibilites_dette_2046.csv <- eP, eQ, eS")
(OUT / "JOURNAL.txt").write_text(f"Base de résultats, configuration {conf}\n" + "\n".join(journal) + "\n")
print("\n".join(journal))
