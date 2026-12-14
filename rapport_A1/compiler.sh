#!/bin/bash
# Rapport A1 : figures puis compilation pandoc + XeLaTeX. Usage : bash rapport_A1/compiler.sh [--sans-figures]
set -e
cd "$(dirname "$0")"
[ "$1" = "--sans-figures" ] || python3 figures.py
mkdir -p build
python3 - <<'P'
import pathlib, re
parts = ["00_tete.md", "01_synthese.md", "02_cadre.md", "03_programmes.md", "04_macro.md", "05_niveau_de_vie.md", "06_efficacite.md", "07_limites.md", "08_annexes.md"]
txt = "\n\n".join(pathlib.Path(f).read_text().rstrip() + "\n" for f in parts)
# une liste doit être précédée d'une ligne vide (sinon pandoc la fusionne au paragraphe)
lignes, out = txt.split("\n"), []
for i, l in enumerate(lignes):
    if re.match(r"^(\s*)([-*]|\d+\.) ", l) and out and out[-1].strip() and not re.match(r"^\s*([-*]|\d+\.) ", out[-1]) \
            and not out[-1].lstrip().startswith(("|", ":::")) and not re.match(r"^\s+", l):
        out.append("")
    out.append(l)
pathlib.Path("build/rapport.md").write_text("\n".join(out))
P
pandoc build/rapport.md -o build/rapport.tex --standalone --top-level-division=chapter --lua-filter=encadres.lua \
  -f markdown+raw_tex+pipe_tables+implicit_figures+fenced_divs+superscript --resource-path=.:figures
cd build && cp ../entete.tex . && ln -sfn ../figures figures
xelatex -interaction=nonstopmode rapport.tex > compilation.log 2>&1 || true
xelatex -interaction=nonstopmode rapport.tex > compilation.log 2>&1 || { tail -30 compilation.log; exit 1; }
grep -c "^! " compilation.log && grep -A3 "^! " compilation.log | head -20 || true
echo "PDF : rapport_A1/build/rapport.pdf"
