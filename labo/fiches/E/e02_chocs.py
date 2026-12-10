"""Chantier E — réponses à des chocs simples documentés (p8 + regime_lot1("R2"), règle figée)."""
import json, pathlib, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pandas as pd
import outils_e as O
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
code = sys.argv[1] if len(sys.argv) > 1 else "R2"
out = {}
L = []
for nom in O.CHOCS:
    t = time.time()
    a, b = O.evaluer_choc(nom, code=code)
    d = O.ecarts(a, b)
    av = O.ecart_avant(a, b)
    out[nom] = {"avant_mesure_ecart_max": av, "ecarts": d.round(4).to_dict(orient="index")}
    L.append(f"### {nom} (écart maximal avant 2027 : {av:.3g} ; {time.time()-t:.0f} s)\n\n" + d.round(3).to_markdown() + "\n")
    print(L[-1], flush=True)
p = pathlib.Path(__file__).resolve().parent / "resultats"
(p / f"e02_chocs_{code}.json").write_text(json.dumps(out, indent=1, default=str))
(p / f"e02_chocs_{code}.md").write_text("\n".join(L))
