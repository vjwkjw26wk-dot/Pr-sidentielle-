"""D7 — Réconciliation des comptes sectoriels, stocks-flux et position extérieure nette (PEN).
Usage : d7_comptes.py conf... (références R0, R2, RD et Mélenchon R2 de chaque configuration)."""
import sys, json, pathlib, pickle
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
import m7_series as S
from telechargement import jsonstat_dict
OUT = pathlib.Path(__file__).parent / "resultats"
progs = programmes()
# capacités de financement observées (Eurostat nasa_10_nf_tr, B9, % du PIB), moyenne 2023-2025
OBS = {}
for sec in ("S11", "S12", "S13", "S14_S15", "S1"):
    d = jsonstat_dict(json.loads(S.telecharger("", f"eurostat_nasa_B9_{sec}_FR.json").read_text())) if False else \
        jsonstat_dict(json.loads((pathlib.Path(S.__file__).parents[1] / "data" / "raw" / f"eurostat_nasa_B9_{sec}_FR.json").read_text()))
    v = {int(k[-1]): x for k, x in d.items() if k[0] == "PAID"}
    OBS[sec] = {a: 100 * v[a] / float(S.macro().pib_cp[a]) for a in (2023, 2024, 2025)}
PEN_2025 = -29.6        # Banque de France, rapport annuel 2025 de la balance des paiements [D]
PART_DETTE_RDM = 0.50   # part de la dette publique détenue par les non-résidents (convention C1 du modèle)


def comptes(b, base=None):
    pn = b.pib_nominal
    d = pd.DataFrame({"menages": 100 * b.capacite_menages / pn, "s11": 100 * b.capacite_s11 / pn,
                      "s12": 100 * b.capacite_s12_interets / pn, "apu": 100 * b.solde / pn,
                      "ext": 100 * b.solde_exterieur / pn, "Z": 100 * b.supplement_demande_fermeture / b.pib})
    d["residu"] = d.menages + d.s11 + d.s12 + d.apu - d.ext
    # écarts statistiques de base (modèle − observé, moyenne 2023-2025), tenus constants en part du PIB
    e = base if base is not None else {
        "menages": np.mean([d.menages[a] - OBS["S14_S15"][a] for a in (2023, 2024, 2025)]),
        "s11": np.mean([d.s11[a] - OBS["S11"][a] for a in (2023, 2024, 2025)]),
        "s12": np.mean([d.s12[a] - OBS["S12"][a] for a in (2023, 2024, 2025)]),
        "apu": np.mean([d.apu[a] - OBS["S13"][a] for a in (2023, 2024, 2025)]),
        "ext": np.mean([d.ext[a] - OBS["S1"][a] for a in (2023, 2024, 2025)])}
    d["residu_hors_ecarts_base"] = d.residu - (e["menages"] + e["s11"] + e["s12"] + e["apu"] - e["ext"])
    # stocks-flux
    d["ajust_dette_apu"] = 100 * (b.dette.diff() + b.solde) / pn
    d["ajust_dette_s11"] = 100 * (b.dette_s11.diff() + b.capacite_s11) / pn
    # PEN : accumulation du solde extérieur (corrigé de l'écart de base), sans effets de valorisation
    pen = {2025: PEN_2025 * pn[2025] / 100}
    for t in range(2026, int(b.index.max()) + 1):
        pen[t] = pen[t - 1] + (b.solde_exterieur[t] - e["ext"] / 100 * pn[t])
    d["PEN"] = 100 * pd.Series(pen) / pn
    d["dette_apu_rdm"] = -PART_DETTE_RDM * b.dette_pib
    d["PEN_hors_dette_publique"] = d.PEN - d.dette_apu_rdm
    d["rev_prim"] = 100 * b.revenus_primaires_nets / pn
    d["rendement_implicite_PEN"] = 100 * d.rev_prim / d.PEN.replace(0, np.nan)
    # D8 : PEN du moteur (comptes extérieurs v3), patrimoine et épargne des ménages
    if "pen" in b:
        d["PEN_moteur"] = 100 * b.pen / pn
    if "patrimoine_financier_menages" in b:
        d["patrimoine_fin_men"] = 100 * b.patrimoine_financier_menages / pn
    d["rdb"] = 100 * b.rdb / pn
    d["taux_epargne"] = b.taux_epargne
    d["conso_fermeture_nom"] = 100 * b.conso_fermeture * b.pc / pn
    d["prelev_patrimoine"] = 100 * b.prelevements_patrimoine / pn if "prelevements_patrimoine" in b else 0.0
    d["dette_s11"] = 100 * b.dette_s11 / pn
    return d, e


rows, base = [], {}
for conf in sys.argv[1:]:
    env = G.Environnement.charger(conf, "part_constante")
    for code in ("R0", "R2", "RD"):
        r = G.simuler(env, G.regime_central(code, "centrale")); b = r["trajectoire"]
        d, e = comptes(b); base[(conf, code)] = e
        rows.append(d.assign(conf=conf, regime=code, cas="reference"))
        if code == "R2":
            a = G.simuler(env, G.regime_central(code, "centrale"), progs["melenchon"], effort_impose=r["effort"], ref_traj=b)["trajectoire"]
            rows.append(comptes(a, e)[0].assign(conf=conf, regime=code, cas="melenchon"))
    print(conf, "fait", flush=True)
D = pd.concat(rows).reset_index().rename(columns={"index": "annee"})
D.to_csv(OUT / ("d7_comptes_" + "_".join(sys.argv[1:]) + ".csv"), index=False)
json.dump({f"{k[0]}|{k[1]}": {kk: round(float(v), 3) for kk, v in e.items()} for k, e in base.items()},
          open(OUT / ("d7_ecarts_base_" + "_".join(sys.argv[1:]) + ".json"), "w"), indent=1)
cols = ["menages", "s11", "s12", "apu", "ext", "Z", "residu", "residu_hors_ecarts_base", "ajust_dette_apu", "ajust_dette_s11",
        "PEN", "PEN_hors_dette_publique", "rev_prim"] + [c for c in ("PEN_moteur", "patrimoine_fin_men", "taux_epargne") if c in D]
print(D[D.annee.isin([2023, 2025, 2030, 2036, 2046])].set_index(["conf", "regime", "cas", "annee"])[cols].round(2).to_string())
print(json.dumps({f"{k[0]}|{k[1]}": {kk: round(float(v), 2) for kk, v in e.items()} for k, e in base.items()}, indent=0))
