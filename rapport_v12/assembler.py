"""Assemble les chapitres (remplacement des marqueurs !!FIG:...!!, !!TAB_...!!, !!TEXTE_...!!) et compile en PDF.
Usage : python3 rapport_v12/assembler.py [rapport|audit|guide]"""
import pathlib, re, subprocess, sys
E = pathlib.Path(__file__).resolve().parent
TAB = E / "tableaux"
VOLUMES = {
    "rapport": ("metadonnees.yaml", ["00_avant_propos", "01_problematique", "02_mecanismes", "03_modele", "04_traduction",
                                     "05_transmission", "06_europe", "07_resultats", "07b_approfondissements", "08b_menage", "08_distribution", "09_incertitudes",
                                     "10_conclusion", "annexes"], "rapport_v12.pdf"),
    "audit": ("audit/metadonnees.yaml", ["audit/audit", "audit/audit_v12"], "audit_scientifique_v12.pdf"),
    "guide": ("guide/metadonnees.yaml", ["guide/guide"], "guide_de_lecture.pdf"),
}


RENVOIS = {"sec:fermeture": "sec:mecanismes", "sec:robustesse-env": "sec:incertitudes", "sec:annee": "sec:modele",
           "sec:theorie": "sec:mecanismes", "sec:comportements": "sec:incertitudes", "sec:annexe-c": "sec:annexe-corpus",
           "sec:annexe-j": "sec:annexe-reproduction", "sec:gel": "sec:annexe-reproduction", "sec:annexe-e": "sec:annexe-tableaux",
           "sec:annexe-i": "sec:mecanismes", "sec:annexe-k": "sec:conclusion", "sec:robustesse": "sec:incertitudes",
           "sec:architecture": "sec:modele", "sec:incidence": "sec:transmission", "sec:annexe-b": "sec:equations"}


def fig(m):
    nom, titre, legende = (m.group(1).split("|") + ["", ""])[:3]
    return f"![**{titre}** {legende}](figures/{nom}.pdf){{width=100%}}\n"


def remplacer(s):
    s = re.sub(r"!!FIG:([^!]+)!!", fig, s)
    tabs = {f.stem.lower(): f for f in TAB.glob("*.md")}
    s = re.sub(r"!!TAB_([A-Za-z0-9_]+)!!", lambda m: "\n```{=latex}\n\\begin{footnotesize}\n```\n\n" + tabs[m.group(1).lower()].read_text()
               + "\n```{=latex}\n\\end{footnotesize}\n```\n", s)
    s = re.sub(r"!!TEXTE_([A-Za-z0-9_]+)!!", lambda m: (TAB / f"texte_{m.group(1).lower()}.md").read_text() + "\n", s)
    s = re.sub(r"!!INCLURE:([^!]+)!!", lambda m: (E / m.group(1)).read_text() + "\n", s)
    s = s.replace("ᵉ", "\\textsuperscript{e}").replace("ʳ", "\\textsuperscript{r}").replace("ᵈ", "\\textsuperscript{d}")
    for a, b in RENVOIS.items():
        s = s.replace("\\ref{" + a + "}", "\\ref{" + b + "}")
    return s


def compiler(vol):
    meta, chap, sortie = VOLUMES[vol]
    (E / "build" / "src").mkdir(parents=True, exist_ok=True)
    fichiers = []
    for c in chap:
        p = E / (c if "/" in c else f"chapitres/{c}") 
        p = p.with_suffix(".md")
        out = E / "build" / "src" / (p.stem + ".md")
        out.write_text(remplacer(p.read_text()))
        fichiers.append(str(out))
    cmd = ["pandoc", str(E / meta), *fichiers, "-o", str(E / "build" / sortie), "--pdf-engine=xelatex",
           ("--top-level-division=chapter" if vol == "rapport" else "--top-level-division=section"), f"--resource-path={E}:{E / 'figures'}", "--lua-filter", str(E / "filtre.lua"),
           "-f", "markdown+raw_tex+tex_math_dollars+pipe_tables+implicit_figures+fenced_divs"]
    tex = cmd[:]; tex[tex.index("-o") + 1] = str(E / "build" / sortie.replace(".pdf", ".tex"))
    subprocess.run(tex + ["--standalone"], check=True, cwd=E)
    r = subprocess.run(cmd, cwd=E, capture_output=True, text=True)
    (E / "build" / f"{vol}.log").write_text(r.stdout + r.stderr)
    if r.returncode:
        print(r.stderr[-3000:]); sys.exit(1)
    print("PDF :", E / "build" / sortie)


if __name__ == "__main__":
    for v in (sys.argv[1:] or ["rapport"]):
        compiler(v)
