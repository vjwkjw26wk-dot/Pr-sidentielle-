#!/bin/bash
# Rapport v2.x : tableaux générés puis compilation pandoc + XeLaTeX. Usage : bash rapport_v20/compiler.sh
set -e
cd "$(dirname "$0")"
R=..
python3 - <<'P'
import yaml, pandas as pd, json, pathlib, subprocess
R = pathlib.Path("..")
reg = yaml.safe_load(open(R / "labo/registre_lacunes.yaml"))
t = pd.DataFrame([{"id": x["id"], "titre": x["titre"], "gravité": x.get("gravite", ""), "priorité": x.get("priorite", ""),
                   "statut": x.get("statut", "")} for x in reg]).sort_values(["priorité", "id"])
pathlib.Path("tab_registre.md").write_text(t.to_markdown(index=False))
f = R / "labo/banc/rapports/reference-v1.2.md"
pathlib.Path("banc_reference.md").write_text(f.read_text().split("\n", 1)[1] if f.exists() else "*Banc d'essai en cours.*\n")
for n in ("tab_scenarios", "tab_registre", "banc_reference"):
    subprocess.run(["pandoc", f"{n}.md", "-t", "latex", "-o", f"{n}.tex", "--shift-heading-level-by=1"], check=True)
P
mkdir -p build livrables
sed -i -E "s/\\\\(sub)*section\{/\\\\subsubsection*{/" banc_reference.tex
pandoc rapport.md -o build/rapport_v2.1.pdf --pdf-engine=xelatex --resource-path=.:figures \
  -f markdown+raw_tex+tex_math_dollars+pipe_tables+implicit_figures 2> build/compilation.log || { tail -30 build/compilation.log; exit 1; }
cp build/rapport_v2.1.pdf livrables/rapport_v2.1_2026-11-29.pdf
echo "PDF : rapport_v20/livrables/rapport_v2.1_2026-11-29.pdf"
