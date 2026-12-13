"""A2 (D8) — Décomposition de la PEN de la référence R2 (pE6) et spécification fondée sur les stocks, calculée HORS
MODÈLE sur les séries déjà produites (labo/fiches/D7/resultats). Aucune simulation n'est lancée.
Entrées : d7_comptes_pE6.csv (ext, rev_prim, PEN, dette) ; d7_references.pkl (pE3 : intérêts APU, PIB nominal),
lu avec des classes factices (aucun import du moteur). Usage : python3 -I labo/fiches/D8/agents/A2_projection_pen.py"""
import pathlib, pickle
import numpy as np
import pandas as pd
D7 = pathlib.Path(__file__).resolve().parents[2] / "D7" / "resultats"
OUT = pathlib.Path(__file__).parent


class _U(pickle.Unpickler):
    def find_class(self, mod, name):
        if mod.startswith("m") and mod[1:2].isdigit():
            return type(name, (dict,), {"__setstate__": lambda s, st: s.update(st if isinstance(st, dict) else {"_": st})})
        return super().find_class(mod, name)


ref = _U(open(D7 / "d7_references.pkl", "rb")).load()
r3 = ref["R2"]                                   # pE3, R2 (trajectoire réelle identique à pE6, dette 208,5 vs 211,6)
tl = pd.Series(ref["exogenes"]["taux_long"])
c = pd.read_csv(D7 / "d7_comptes_pE6.csv")
c = c[(c.regime == "R2") & (c.cas == "reference")].set_index("annee")
AN = list(range(2025, 2048))
Y = r3.pib_nominal.loc[AN]                       # M€ (pE3 = pE6 en volume et prix, cf. D7 §3)
dette = -2 * c.dette_apu_rdm.loc[AN] / 100       # dette / PIB pE6
INT = (r3.interets / r3.pib_nominal).loc[AN] * dette / (r3.dette_pib.loc[AN] / 100)   # intérêts APU / PIB, mis à l'échelle pE6
ext, rp = c.ext.loc[AN] / 100, c.rev_prim.loc[AN] / 100
E_EXT = 0.00293                                   # écart de base (d7_ecarts_base_pE6.json)
g = Y / Y.shift(1)

# ---- paramètres [D] Eurostat bop_c6 / bop_iip6, cf. A2_donnees_exterieures.py
PEN25 = -0.296
G_SH = 0.492          # passifs extérieurs des APU (valeur de marché) / dette Maastricht, 2025
A_Y = 3.24            # actifs extérieurs bruts hors dérivés / PIB, 2025
R_LP = 0.0344         # rendement apparent des passifs extérieurs privés, moyenne 2023-2025
DELTA = 0.0020        # r_actifs − r_passifs privés, moyenne 2023-2025 (0,44 % en 2015-2025)
S_I = 0.55            # part des intérêts des APU versée aux non-résidents (2023-2025 : 47,7 / 55,4 / 58,7 %)


def trajectoire(s_i=S_I, r_lp=R_LP, theta=0.0, delta_path=None, derive=0.0, g_sh=None, prive=True):
    """Renvoie un DataFrame (% PIB) : PEN, P (PEN hors dette publique), revenus modifiés, solde extérieur modifié.
    Ancrage : en 2025 les nouveaux revenus égalent ceux du modèle (niveau observé conservé, v2) ; seuls changent
    les termes dynamiques : intérêts publics versés à l'étranger (part s_i du niveau au lieu de 50 % de l'écart),
    revenus nets de la position privée r_lp × P_{t-1}, prime de rendement delta × A_{t-1}."""
    g_sh = pd.Series(G_SH, index=AN) if g_sh is None else g_sh
    dp = pd.Series(DELTA, index=AN) if delta_path is None else delta_path
    rl = r_lp + theta * (tl.loc[AN] - tl.loc[2025]) / 100
    N, P, R, X = {2025: PEN25}, {2025: PEN25 + g_sh[2025] * dette[2025]}, {}, {}
    # terme du modèle à neutraliser : −0,5 × (INT − INT_2025) + dividendes (inchangés)
    for t in AN[1:]:
        pub_mod = -0.5 * (INT[t] - INT[2025])
        pub_new = -s_i * (INT[t] - INT[2025])
        priv = (rl[t] * P[t - 1] / g[t] - R_LP * P[2025]) if prive else 0.0   # écart au niveau 2025 (ancré)
        prime = (dp[t] - DELTA) * A_Y / g[t]
        R[t] = rp[t] - pub_mod + pub_new + priv + prime
        X[t] = ext[t] - rp[t] + R[t]
        N[t] = N[t - 1] / g[t] + X[t] - E_EXT + derive
        P[t] = N[t] + g_sh[t] * dette[t]
    return pd.DataFrame({"PEN": pd.Series(N), "PEN_hors_APU": pd.Series(P), "rev_prim_sec": pd.Series(R),
                         "solde_ext": pd.Series(X)}) * 100


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    # 0. contrôle : reproduction de la PEN du CSV avec les flux du modèle
    N = {2025: PEN25}
    for t in AN[1:]:
        N[t] = N[t - 1] / g[t] + ext[t] - E_EXT
    print("contrôle PEN 2046 recalculée / CSV :", round(100 * N[2046], 2), round(c.PEN[2046], 2))
    # 1. décomposition de la PEN 2046 (points de PIB) : contribution actualisée par la croissance nominale
    disc = {t: Y[t] / Y[2046] for t in AN}
    comp = {"position initiale (−29,6 %, érodée par la croissance)": 100 * PEN25 * disc[2025]}
    bs = ext - rp
    rp_niv = rp[2025]
    pub = -0.5 * (INT - INT[2025])
    autre = rp - rp_niv - pub
    for nom, f in [("solde des biens et services", bs), ("revenus primaires+secondaires au niveau 2025", pd.Series(rp_niv, index=AN)),
                   ("hausse des intérêts publics versés (50 %)", pub), ("autres variations des revenus (dividendes)", autre),
                   ("correction d'écart de base (−0,293)", pd.Series(-E_EXT, index=AN))]:
        comp[nom] = 100 * sum(f[t] * disc[t] for t in AN[1:] if t <= 2046)
    comp["TOTAL"] = sum(comp.values())
    print("\nDécomposition PEN 2046, R2 pE6 :"); [print(f"  {k:55s} {v:7.1f}") for k, v in comp.items()]
    print("\nTrajectoires (2025-2046) :")
    print(pd.DataFrame({"PIB_nom_g%": 100 * (g - 1), "dette": 100 * dette, "INT_APU": 100 * INT, "taux_long": tl.loc[AN],
                        "biens_serv": 100 * bs, "rev_prim_modele": 100 * rp, "ext": 100 * ext}).loc[[2025, 2030, 2036, 2040, 2046]].round(2).to_string())
    # 2. variantes de la spécification proposée
    conv = pd.Series(np.linspace(G_SH, 0.57, len(AN)), index=AN)
    fade = pd.Series(np.interp(AN, [2025, 2035, 2047], [DELTA, 0.0, 0.0]), index=AN)
    V = {"M0 modèle (CSV)": trajectoire(s_i=0.5, prive=False),
         "S1 centrale (s_i 0,55 ; r_lp 3,44 % ; delta 0,20)": trajectoire(),
         "S1a s_i 0,45 (moy. 2015-2025)": trajectoire(s_i=0.45),
         "S1b s_i 0,60": trajectoire(s_i=0.60),
         "S2 r_lp suit le taux long (theta 0,5)": trajectoire(theta=0.5),
         "S3 prime de rendement nulle dès 2035": trajectoire(delta_path=fade),
         "S4 prime 0,44 (moy. 2015-2025)": trajectoire(delta_path=pd.Series(0.0044, index=AN)),
         "S5 part étrangère → 57 % (valeur nominale)": trajectoire(g_sh=conv),
         "S6 dérive statistique −0,9 pt/an (KA+EO 2016-2025 hors 2025)": trajectoire(derive=-0.009),
         "S7 dérive −0,4 pt/an": trajectoire(derive=-0.004)}
    rows = []
    for k, d in V.items():
        rows.append({"variante": k, **{f"PEN_{a}": d.PEN[a] for a in (2030, 2036, 2046)},
                     **{f"horsAPU_{a}": d.PEN_hors_APU[a] for a in (2036, 2046)},
                     "rev_2046": d.rev_prim_sec[2046], "ext_2046": d.solde_ext[2046]})
    T = pd.DataFrame(rows).set_index("variante")
    print("\nVariantes (% PIB) :"); print(T.round(1).to_string())
    T.to_csv(OUT / "A2_variantes_pen.csv")
    pd.Series(comp).to_csv(OUT / "A2_decomposition_pen_2046.csv")
