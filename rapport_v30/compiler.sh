#!/bin/bash
# Rapport économique v3.0 : figures, tableaux, puis compilation pandoc + XeLaTeX.
# Usage : bash rapport_v30/compiler.sh [--sans-figures]
set -e
cd "$(dirname "$0")"
[ "$1" = "--sans-figures" ] || python3 figures.py
mkdir -p build livrables
python3 - <<'P'
import pathlib, re, pandas as pd
s = pathlib.Path("rapport.md").read_text()
def tab(m):
    n = m.group(1); f = pathlib.Path("tableaux") / f"{n}.md"
    if not f.exists() and (pathlib.Path("tableaux") / f"{n}.csv").exists():
        d = pd.read_csv(pathlib.Path("tableaux") / f"{n}.csv")
        return d.to_markdown(index=False, floatfmt=".2f").replace(".", ",")
    return f.read_text() if f.exists() else f"*Tableau {n} indisponible.*"
for k in ("COMBINAISONS", "CONCLUSIONS"):
    f = pathlib.Path(f"{k.lower()}.md")
    s = s.replace("{{%s}}" % k, f.read_text() if f.exists() else "*Section en cours de rédaction.*")
s = re.sub(r"\{\{TABLE:([\w]+)\}\}", tab, s)
assert "{{" not in s, "marqueur non remplacé"
pathlib.Path("build/rapport_complet.md").write_text(s)
P
pandoc --columns=50 build/rapport_complet.md -o build/rapport_v3.0.pdf --pdf-engine=xelatex --resource-path=.:figures \
  -f markdown+raw_tex+tex_math_dollars+pipe_tables+implicit_figures 2> build/compilation.log || { tail -30 build/compilation.log; exit 1; }
echo "PDF de travail : rapport_v30/build/rapport_v3.0.pdf"
