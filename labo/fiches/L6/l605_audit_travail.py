"""L6-01 — audit de l'autofinancement des baisses de prélèvements sur le travail (cotisations employeurs, CSG activité).
Hypothèses testées (traductions modifiées, M8 inchangé) :
  V0 central ; V1 rémunération publique indexée sur le salaire brut (correction : la baisse de cotisations des
  employeurs privés ne réduit pas la paie publique) ; V2 effet de long terme sur u* ×0,41 (pente de la courbe de
  salaire β = 0,044, équation estimée v1.2, au lieu de 0,018 Mésange) ; V3 élasticité du coût cible au coin 0,5 ;
  V4 sans choc immédiat de coût ; V5 = V1 + V2 (hypothèse prudente) ; ρ = 0,10 et 0,35 (configurations pG1_r10/r35).
Indicateurs : coût net actualisé (prix de la référence ; variante prix propres), CAP, MVPF, emploi, autofinancement."""
import sys, pathlib, pickle, copy
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(pathlib.Path(__file__).parent)]
import numpy as np, pandas as pd
import m23_regimes as G, m25_programmes as P, m46_evaluation as E46
OUT = pathlib.Path(__file__).parent / "resultats"
TR = pickle.load(open(OUT / "l601_traductions.pkl", "rb"))
MES = ["M08_cotis_employeurs_-10Md", "M12_CSG_activite_-1pt"]
DEB = 2028


def modifier(trad, coin=1.0, pub=False, choc=True):
    t = copy.deepcopy(trad); ec = t["ecarts"]
    mode, niv = ec.get("niveaux", ("dictionnaire", {}))
    niv = dict(niv or {})
    if "coin_socio_fiscal" in niv:
        niv["coin_socio_fiscal"] = niv["coin_socio_fiscal"] * coin
    if pub and "choc_salaire" in ec:
        cs = ec["choc_salaire"][1]
        off = -float(pd.Series(cs).sum())                    # log du choc de coût : la paie publique suit le brut
        idx = range(2019, 2048)
        niv["salaire_public"] = pd.Series({a: (off if a >= DEB else 0.0) for a in idx}).add(
            niv.get("salaire_public", pd.Series(0.0, index=idx)), fill_value=0.0)
    ec["niveaux"] = (mode, niv)
    if not choc:
        ec.pop("choc_salaire", None)
    return t


VARIANTES = {"V0_central": {}, "V1_paie_publique_brut": {"pub": True}, "V2_beta_0044": {"coin": 0.41},
             "V3_sigma_05": {"coin": 0.5}, "V4_sans_choc_immediat": {"choc": False},
             "V5_prudente": {"pub": True, "coin": 0.41}}
rows, prud = [], {}
for conf in ("pG1", "pG1_r10", "pG1_r35"):
    env = G.Environnement.charger(conf, "part_constante"); reg = G.regime_central("R0", "centrale")
    b = G.simuler(env, reg)["trajectoire"]
    for k in MES:
        s0 = None
        for vn, kw in (VARIANTES.items() if conf == "pG1" else [("V0_central", {})]):
            a = G.simuler(env, reg, P.programme(modifier(TR[k]["trad"], **kw)), ref_traj=b)["trajectoire"]
            ev = E46.evaluer(a, b); v = ev["va"][("central", 2046)]
            col = "cotisations" if k.startswith("M08") else "fp_impots_menages"
            if s0 is None:
                s0 = (a[col][DEB] / a.pib_nominal[DEB] - b[col][DEB] / b.pib_nominal[DEB])
            statique = -E46._reel(s0 * b.pib_nominal, b, E46.CONVENTIONS)
            st_va = E46.valeur_actuelle(statique, 0.032, DEB, 2046)
            sp = lambda x: x.solde + x.interets  # noqa: E731
            cout_propre = -((sp(a) / a.pc - sp(b) / b.pc) * float(b.pc[2025]))
            cp_va = E46.valeur_actuelle(cout_propre, 0.032, DEB, 2046)
            rows.append({"conf": conf, "mesure": k[:3], "variante": vn, "cout_VA_Md": v["cout_net_VA_M€"] / 1e3,
                         "cout_prix_propres_VA_Md": cp_va / 1e3, "statique_VA_Md": st_va / 1e3,
                         "autofinancement_%": 100 * (1 - v["cout_net_VA_M€"] / st_va),
                         "autofin_prix_propres_%": 100 * (1 - cp_va / st_va),
                         "cap_VA_Md": v["cap_VA_M€"] / 1e3, "mvpf": v["mvpf"],
                         "emploi_2030": ev["effets"][2030]["emploi_k"], "emploi_2036": ev["effets"][2036]["emploi_k"],
                         "emploi_2046": ev["effets"][2046]["emploi_k"], "dette_2046": ev["effets"][2046]["dette_pt"]})
            if conf == "pG1" and vn == "V5_prudente":
                prud[k] = {"traj": a, "eval": ev}
            pd.DataFrame(rows).to_csv(OUT / "l605_audit_travail.csv", index=False)
        print(conf, k, "fait", flush=True)
pickle.dump(prud, open(OUT / "l605_prudente.pkl", "wb"))
pd.set_option("display.width", 250)
print(pd.DataFrame(rows).round(1).to_string())
