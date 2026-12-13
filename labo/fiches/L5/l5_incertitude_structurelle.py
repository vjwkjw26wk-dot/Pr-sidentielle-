"""Lot 5, premier pas (13 déc. 2026) : incertitude structurelle des comparaisons de programmes.

Émulateur additif de premier ordre autour de la configuration centrale pE8 (R2, 2046) : pour chaque convention
incertaine k, l'effet de passer de la valeur centrale à une alternative est mesuré par des simulations existantes
(écart entre deux configurations qui ne diffèrent que par k) ; les effets sont supposés additifs (interactions non
captées : à contrôler par des simulations jointes). Poids : centrale 1/2, alternatives 1/4 chacune [H].
Sorties : distribution de l'effet sur la dette 2046 et le PIB 2046 par programme, probabilités d'ordre."""
import itertools, pathlib, numpy as np, pandas as pd
D = pathlib.Path(__file__).parents[1] / "D4" / "resultats"
OUT = pathlib.Path(__file__).parent / "resultats"; OUT.mkdir(exist_ok=True)
V = pd.concat([pd.read_csv(D / f"{n}_variantes.csv") for n in ("eH", "eI", "eA", "eB", "e1")])
V = V[(V.annee == 2046) & (V.regime == "R2")].drop_duplicates(["conf", "variante"], keep="first")
PROGS = ["melenchon", "le_pen", "philippe", "philippe_alt"]


def val(conf, ind):
    return V[V.conf == conf].set_index("variante")[ind].reindex(PROGS)


DIMS = {  # dimension : (configuration de base, {alternative : configuration})
    "vitesse de Z (ρ)": ("pE8", {"ρ 0,10": "pE8_r10", "ρ 0,35": "pE8_r35"}),
    "allocation de Z": ("pE8", {"60/40 sans capital": "pE8_zf"}),
    "emploi public φ": ("pE1", {"φ 0": "pE1_phi0", "φ 0,5": "pE1_phi50"}),
    "demande mondiale": ("pE2", {"métrique FMI": "pE2_dm"}),
}
res = {}
for ind in ("dette_pt", "PIB_%"):
    centre = val("pE8", ind)
    deltas = {d: {"central": centre * 0} | {k: val(c, ind) - val(b, ind) for k, c in alts.items()} for d, (b, alts) in DIMS.items()}
    tirages, poids = [], []
    for combo in itertools.product(*[list(x.items()) for x in deltas.values()]):
        w = np.prod([0.5 if k == "central" else 0.5 / (len(deltas[d]) - 1) for d, (k, _) in zip(deltas, combo)])
        tirages.append(centre + sum(v for _, v in combo)); poids.append(w)
    T = pd.DataFrame(tirages); w = np.array(poids) / sum(poids)

    def q(s, p):
        o = np.argsort(s.values); c = np.cumsum(w[o]); return float(s.values[o][np.searchsorted(c, p)])
    res[ind] = pd.DataFrame({"central": centre, "p10": {p: q(T[p], .10) for p in PROGS}, "p50": {p: q(T[p], .5) for p in PROGS},
                             "p90": {p: q(T[p], .90) for p in PROGS}, "min": T.min(), "max": T.max(),
                             "P(>0)": {p: float(w[(T[p] > 0).values].sum()) for p in PROGS}})
    if ind == "dette_pt":
        ordre = T[["melenchon", "le_pen", "philippe"]].apply(lambda r: " > ".join(r.sort_values(ascending=False).index), axis=1)
        res["ordre_dette"] = pd.Series(w, index=ordre.values).groupby(level=0).sum().sort_values(ascending=False)
L = ["# Incertitude structurelle (émulateur additif, R2, 2046)", ""]
for k, v in res.items():
    L += [f"## {k}", "", v.round(2).to_markdown(), ""]
(OUT / "l5_incertitude_structurelle.md").write_text("\n".join(L))
print("\n".join(L))
