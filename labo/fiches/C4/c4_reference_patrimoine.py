"""C4 — trajectoire du patrimoine des ménages dans la référence R2 de pC4 (états de m42_finance)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from c4_chocs import *  # noqa
env = G.Environnement.charger("pC4", "part_constante")
b = G.simuler(env, regime())["trajectoire"]; st = F.DERNIER_ETAT
L = ["| année | Wf/RDB | Wi/RDB | (Wf+Wi)/RDB | capacité de financement / RDB (%) | taux réel crédits ménages | coût d'usage réel L |", "|---|---|---|---|---|---|---|"]
for t in (2026, 2027, 2031, 2036, 2041, 2046):
    s = st[t]
    L.append(f"| {t} | {s['wf']/s['rdb']:.2f} | {s['wi']/s['rdb']:.2f} | {(s['wf']+s['wi'])/s['rdb']:.2f} | {100*s.get('cf', float('nan'))/s['rdb']:.1f} | {s['rr']:.2f} | {s['L']:.3f} |")
(OUT4 / "c4_reference_patrimoine.md").write_text("\n".join(L)); print("\n".join(L))
