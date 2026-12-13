"""AUD-13 — deux canaux du SMIC (Mélenchon, pG2, R2) : (a) actuel (composition + cible WS) ; (b) cible WS seule
(composition retirée du chômage structurel de la traduction) ; (c) composition seule (smic_ws retiré). Traductions
modifiées en copie ; aucune modification du modèle."""
import sys, pathlib, pickle, copy
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "C"))
from c_commun import *  # noqa
import m31_marche_travail as M31, m25_programmes as P
OUT = pathlib.Path(__file__).parent / "resultats"
tr = traductions()["melenchon"][0]
hausse = next(c[1] for c in tr["curseurs"] if c[0] == "smic"); deb = next(c[2] for c in tr["curseurs"] if c[0] == "smic")
deb = int(deb) + 1 if deb == 2027 else int(deb)       # convention du simulateur (premier budget voté) si 2027
dsm = M31.smic(hausse / 100, "centrale", None)
def sans_composition(t0):
    t = copy.deepcopy(t0); mode, cs = t["ecarts"]["chomage_structurel"]
    d0 = int(min(cs[cs.abs() > 1e-9].index))
    comp = pd.Series({a: (dsm["composition_pt"] * min(1.0, (a - d0 + 1) / M31.MONTEE_COMPOSITION) if a >= d0 else 0.0) for a in cs.index})
    t["ecarts"]["chomage_structurel"] = (mode, cs - comp); return t
def sans_ws(t0):
    t = copy.deepcopy(t0); mode, niv = t["ecarts"]["niveaux"]; niv = dict(niv); niv.pop("smic_ws", None)
    t["ecarts"]["niveaux"] = (mode, niv); return t
V = {"a_actuel": tr, "b_WS_seule": sans_composition(tr), "c_composition_seule": sans_ws(tr)}
env = G.Environnement.charger("pG2", "part_constante"); reg = G.regime_central("R2", "centrale")
r = G.simuler(env, reg); b = r["trajectoire"]
rows = []
for k, t in V.items():
    a = G.simuler(env, reg, P.programme(t), effort_impose=r["effort"], ref_traj=b)["trajectoire"]
    pa = lambda x: x.emploi / (1 - x.chomage / 100)  # noqa: E731
    for y in (2030, 2036, 2046):
        rows.append({"convention": k, "annee": y, **indicateurs(a, b, y),
                     "u_etoile_pt": float(100 * (1 - a.emploi_structurel[y] / pa(a)[y]) - 100 * (1 - b.emploi_structurel[y] / pa(b)[y])),
                     "recettes_pt": 100 * (a.recettes[y] / a.pib_nominal[y] - b.recettes[y] / b.pib_nominal[y])})
D = pd.DataFrame(rows); D.to_csv(OUT / "a208_smic.csv", index=False)
print({k: v for k, v in dsm.items() if k != "diffusion"}, "hausse", hausse)
print(D[D.annee == 2046].round(2).to_string(index=False))
