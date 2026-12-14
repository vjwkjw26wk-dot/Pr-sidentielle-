"""Phase G — combinaisons alternatives (chapitre « efficacité ») : traduites par la chaîne normale (m25.traduire, env. p5
historique, microsimulation calculée, comme les mesures du lot 6) puis simulées CONJOINTEMENT sous A1 (révision générique
de u* de g10). Étape 1 (traduire) : g11 traduire <nom> ; étape 2 (simuler) : g11 simuler.
Les combinaisons sont illustratives : construites à partir des ratios coût / revenu des ménages / emploi des mesures
élémentaires sous A1 (g10), sans optimisation formelle."""
import sys, pathlib, pickle, time
RAC = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(RAC / "src"), str(RAC), str(pathlib.Path(__file__).parent)]
OUT = pathlib.Path(__file__).parent / "resultats"
COMBIS = {
    # C1 : revenus d'activité des ménages modestes et emploi, financement par la fiscalité des successions et du haut du barème
    "C1_travail_modeste": [("cotisations_employeurs", -10.0), ("prime_activite", 10.0), ("formation", 2.0),
                           ("successions", 30.0), ("ir_t4", 50.0)],
    # C2 : C1 + relèvement de l'âge légal à 65 ans (financement par l'allongement de l'activité)
    "C2_travail_modeste_age65": [("cotisations_employeurs", -10.0), ("prime_activite", 10.0), ("formation", 2.0),
                                 ("successions", 30.0), ("ir_t4", 50.0), ("age_legal", 65)],
    # C3 : redistribution ciblée financée par la fiscalité du patrimoine (sans mesure d'offre de travail)
    "C3_redistribution": [("rsa", 10.0), ("prime_activite", 10.0), ("successions", 30.0), ("ir_t4", 50.0)],
}
if sys.argv[1] == "traduire":
    import m23_regimes as G, m25_programmes as P
    from simulateur import executer as X
    env_h = G.Environnement.charger("p5", "historique")
    f = OUT / "g11_traductions.pkl"; res = pickle.load(open(f, "rb")) if f.exists() else {}
    capt = {}; orig = X.construire
    def espion(scenario, *a, **k):
        out = orig(scenario, *a, **k); capt["m16"] = out[3].get("m16"); return out
    X.construire = espion
    for nom in sys.argv[2:]:
        t0 = time.time(); capt.clear()
        trad = P.traduire([(c, v, 2028) for c, v in COMBIS[nom]], env_h, nom, microsimulation="calcul")
        res[nom] = {"trad": trad, "m16": capt.get("m16")}; pickle.dump(res, open(f, "wb"))
        print(nom, f"{time.time() - t0:.0f} s", flush=True)
else:
    import g_commun as K
    import numpy as np, pandas as pd
    import m46_evaluation as E46, m10_couplage as C, m16_distribution_dynamique as M16
    import copy
    from z6_commun import PAR_MD
    F_COIN = PAR_MD["centrale"] / PAR_MD["haute"]
    CONV = dict(E46.CONVENTIONS); CONV["horizons"] = (2031, 2036, 2046)
    def reviser_generique(t0):          # identique à g10
        t = copy.deepcopy(t0); ec = t["ecarts"]
        if "niveaux" in ec:
            mode, niv = ec["niveaux"]; niv = dict(niv)
            if "smic_ws" in niv: niv["smic_ws"] = niv["smic_ws"] * 0.0
            if "coin_socio_fiscal" in niv: niv["coin_socio_fiscal"] = niv["coin_socio_fiscal"] * F_COIN
            ec["niveaux"] = (mode, niv)
        return t
    TR = pickle.load(open(OUT / "g11_traductions.pkl", "rb"))
    base = C.evaluer("base", None); dist0 = C.distribution(base, base); men = dist0.attrs["menages"]
    nv = dist0.set_index("decile").niveau_de_vie_moyen if "decile" in dist0.columns else dist0.niveau_de_vie_moyen
    rows = []
    for VAR in sys.argv[2:] or ["A1"]:
        c = K.conf(VAR); env, reg, eff = K.charger(c["regime"]); v = K.variante_env(c); sauv = K.appliquer_spec(env, c)
        b = K.G.simuler(env, reg, effort_impose=eff, variante_env=v)["trajectoire"]
        for nom in COMBIS:
            tr = reviser_generique(TR[nom]["trad"]); i16 = TR[nom]["m16"] or {}
            a = K.G.simuler(env, reg, K.P.programme(tr), effort_impose=eff, ref_traj=b, variante_env=v)["trajectoire"]
            ev = E46.evaluer(a, b, CONV)
            stat = pd.DataFrame(tr["distribution"]).set_index("decile").variation_euros_par_uc if tr.get("distribution") else pd.Series(0.0, index=range(1, 11))
            ec = tr["ecarts"]; ea = ec.get("emploi_additionnel", (None, None))[1]; seniors = None
            if isinstance(ea, pd.Series) and ea.abs().sum() > 0:
                aj = ec.get("ajust_prestations", (None, pd.Series(dtype=float)))[1]
                seniors = {"actifs": ea, "emploi": ea, "pensions_M": aj if isinstance(aj, pd.Series) else pd.Series(dtype=float)}
            dyn = M16.calculer(men, b, a, prix_fiscal=i16.get("prix_fiscal"), cot_employeurs=i16.get("cot_employeurs"), energie=i16.get("energie"),
                               successions_M=i16.get("successions_M", 0.0), debut=i16.get("debut", 2028), energie_decile=C._profil("energie"),
                               horizons=(2031, 2036), seniors=seniors, transferts=i16.get("transferts"))
            for h in (2031, 2036, 2046):
                x = ev["va"][("central", h)]; corr = 0.0
                if any(cc == "age_legal" for cc, _ in COMBIS[nom]):
                    mb = 0.77 * ((a.salaire * a.emploi / a.pc) - (b.salaire * b.emploi / b.pc)) * float(b.pc[2025])
                    corr = E46.valeur_actuelle(mb, CONV["taux"], CONV["debut"], h)
                r = {"variante": VAR, "combinaison": nom, "annee": h, "cout_net_VA_Md": x["cout_net_VA_M€"] / 1e3,
                     "cap_VA_Md": (x["cap_VA_M€"] - corr) / 1e3, "correction_loisir_Md": -corr / 1e3, **ev["effets"][h]}
                if h in (2031, 2036):
                    g = dyn[h]["global"]; coh = g["coherence"]
                    pct = {d: 100 * (float(stat.get(d, 0.0)) + dyn[h]["decile"][str(d)]["euros_par_uc"]) / float(nv[d]) for d in range(1, 11)}
                    r.update({**{f"D{d}_%": pct[d] for d in range(1, 11)}, "D1_moins_D10": pct[1] - pct[10],
                              "micro_reel_%": coh["somme_micro_reel_hors_successions_pct"], "macro_reel_%": coh["rdb_macro_reel_pct"],
                              "residu_micro_macro": coh["residuel_pct"], "pauvrete_pt": g["pauvrete_apres"] - g["pauvrete_avant"]})
                rows.append(r)
            print(VAR, nom, {h: (round(rr["dette_pt"], 2), round(rr["emploi_k"]), round(rr["rdb_reel_%"], 2)) for h, rr in zip((2031, 2036, 2046), rows[-3:])}, flush=True)
        env.spec.clear(); env.spec.update(sauv)
    pd.DataFrame(rows).to_csv(OUT / f"g11_combinaisons_{'_'.join(sys.argv[2:]) or 'A1'}.csv", index=False, float_format="%.4g")
