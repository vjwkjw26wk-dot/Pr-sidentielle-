"""C1 — corrections comptables (pC1) contre p13 : référence et variantes."""
import sys
from c_commun import *  # noqa
confs = sys.argv[1:] or ["p13", "pC1"]
refs = {c: reference(c) for c in confs}
L = ["# C1 — Référence : " + " / ".join(confs), ""]
for c, d in refs.items():
    L += [f"## {c}", "", d.round(2).to_markdown(), ""]
dfs = [evaluer(c)[1] for c in confs]
df = pd.concat(dfs); df.to_csv(OUT / f"c1_{'_'.join(confs)}.csv", index=False)
for t in (2036, 2046):
    L += [f"## Variantes, {t} (R2 centrale)", "", df[df.annee == t].drop(columns="annee").set_index(["variante", "conf"]).sort_index().round(2).to_markdown(), ""]
(OUT / f"c1_{'_'.join(confs)}.md").write_text("\n".join(L)); print("\n".join(L))
