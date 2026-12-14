"""Phase G — efficacité des politiques : les 23 mesures élémentaires standardisées du lot 6 (traductions
labo/fiches/L6/resultats/l601_traductions.pkl, début 2028) rejouées sous A1 (pAC1, résidu explicite, γ −0,40, ρ 0,20,
R2 figé). Révision générique de u* conforme à Z6 [H] : cible WS du SMIC retirée (double compte), effet du coin
socio-fiscal ramené au calage CICE (×0,024/0,0484). Indicateurs : coût net actualisé (m46), revenu réel des ménages
(CAP, avec correction de loisir pour l'âge légal et la durée du travail, convention L6-04), emploi, PIB, dette, déciles
(statique + M16) avec contrôle micro/macro. Usage : g10 <clé> ... | toutes"""
import sys, pathlib, pickle, copy, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import g_commun as K
import numpy as np, pandas as pd
import m46_evaluation as E46, m10_couplage as C, m16_distribution_dynamique as M16, m43_niveau_vie_elargi as M43
from z6_commun import PAR_MD
OUT = pathlib.Path(__file__).parent / "resultats"
TR = pickle.load(open(K.RAC / "labo/fiches/L6/resultats/l601_traductions.pkl", "rb"))
F_COIN = PAR_MD["centrale"] / PAR_MD["haute"]
CONV = dict(E46.CONVENTIONS); CONV["horizons"] = (2031, 2036, 2046)
TRAVAIL = {"M18_age_legal_65", "M21_37_heures"}
def reviser_generique(t0):
    t = copy.deepcopy(t0); ec = t["ecarts"]
    if "niveaux" in ec:
        mode, niv = ec["niveaux"]; niv = dict(niv)
        if "smic_ws" in niv: niv["smic_ws"] = niv["smic_ws"] * 0.0
        if "coin_socio_fiscal" in niv: niv["coin_socio_fiscal"] = niv["coin_socio_fiscal"] * F_COIN
        ec["niveaux"] = (mode, niv)
    return t
base = C.evaluer("base", None); dist0 = C.distribution(base, base); men = dist0.attrs["menages"]
nv = dist0.set_index("decile").niveau_de_vie_moyen if "decile" in dist0.columns else dist0.niveau_de_vie_moyen
import os
VAR = os.environ.get("VARIANTE", "A1")             # robustesse : V_sansZ, V_rho010, V_rho035 ...
c = K.conf(VAR); env, reg, eff = K.charger(c["regime"]); v = K.variante_env(c); sauv = K.appliquer_spec(env, c)
b = K.G.simuler(env, reg, effort_impose=eff, variante_env=v)["trajectoire"]
cles = list(TR) if sys.argv[1:] == ["toutes"] else sys.argv[1:]
rows = []
for k in cles:
    tr = reviser_generique(TR[k]["trad"]); i16 = TR[k]["m16"] or {}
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
        if k in TRAVAIL:
            mb = 0.77 * ((a.salaire * a.emploi / a.pc) - (b.salaire * b.emploi / b.pc)) * float(b.pc[2025])
            corr = E46.valeur_actuelle(mb, CONV["taux"], CONV["debut"], h)
        cap = x["cap_VA_M€"] - corr; m = E46.mvpf(cap, x["cout_net_VA_M€"])
        r = {"variante": VAR, "mesure": k, "annee": h, "cout_net_VA_Md": x["cout_net_VA_M€"] / 1e3, "cap_revenus_VA_Md": x["cap_revenus_VA_M€"] / 1e3,
             "cap_services_VA_Md": x["cap_services_VA_M€"] / 1e3, "correction_loisir_Md": -corr / 1e3, "cap_VA_Md": cap / 1e3,
             "mvpf": m["mvpf"], "lecture_mvpf": m["type"], **{f"{kk}": vv for kk, vv in ev["effets"][h].items()}}
        if h in (2031, 2036):
            g = dyn[h]["global"]; coh = g["coherence"] if isinstance(g["coherence"], dict) else {}
            pct = {d: 100 * (float(stat.get(d, 0.0)) + dyn[h]["decile"][str(d)]["euros_par_uc"]) / float(nv[d]) for d in range(1, 11)}
            r.update({"D1_%": pct[1], "D10_%": pct[10], "D1_moins_D10": pct[1] - pct[10], "moyenne_deciles_%": float(np.mean(list(pct.values()))),
                      "micro_reel_%": coh.get("somme_micro_reel_hors_successions_pct"), "macro_reel_%": coh.get("rdb_macro_reel_pct"),
                      "residu_micro_macro": coh.get("residuel_pct")})
        rows.append(r)
    print(k, round(rows[-2]["cout_net_VA_Md"], 1), round(rows[-2]["cap_VA_Md"], 1), round(rows[-2]["emploi_k"]), round(rows[-2]["dette_pt"], 2), flush=True)
env.spec.clear(); env.spec.update(sauv)
pd.DataFrame(rows).to_csv(OUT / f"g10_mesures_{VAR}_{'toutes' if sys.argv[1:] == ['toutes'] else '_'.join(x[:3] for x in cles)}.csv", index=False, float_format="%.4g")
