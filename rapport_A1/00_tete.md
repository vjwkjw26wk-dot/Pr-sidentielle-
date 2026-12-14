---
lang: fr-FR
documentclass: scrreprt
classoption: [fontsize=10.5pt, paper=a4, parskip=half-, headings=standardclasses, open=any]
geometry: [top=26mm, bottom=26mm, inner=27mm, outer=27mm]
toc: false
header-includes: |
  \input{entete.tex}
---

```{=latex}
\begin{titlepage}
\newgeometry{top=0mm,bottom=0mm,left=0mm,right=0mm}
\noindent\colorbox{encre}{\begin{minipage}[t][0.42\paperheight][t]{\paperwidth}
\vspace*{34mm}\hspace*{24mm}\begin{minipage}{0.78\paperwidth}\color{white}\sffamily
{\small\MakeUppercase{Étude comparative} \enskip·\enskip Décembre 2026}\\[10mm]
{\fontsize{30}{34}\selectfont\bfseries Programmes présidentiels 2027}\\[4mm]
{\fontsize{17}{22}\selectfont Conséquences économiques, budgétaires et sociales\\des programmes Mélenchon, Le Pen et Philippe}\\[8mm]
{\color{white!75!encre}\small Activité, emploi, prix, finances publiques, niveau de vie et redistribution\\à cinq, dix et vingt ans}
\end{minipage}\end{minipage}}
\vspace*{16mm}

\hspace*{24mm}\begin{minipage}{0.70\paperwidth}\sffamily\small\color{encre}
{\color{mel}\rule{14mm}{2.5pt}}\,{\color{lp}\rule{14mm}{2.5pt}}\,{\color{phi}\rule{14mm}{2.5pt}}\\[6mm]
Simulations réalisées avec le modèle macroéconomique et de microsimulation du projet « Présidentielle »,\\
configuration analytique A1 (gelée le 14 décembre 2026).\\[5mm]
\textbf{Version de travail soumise à validation} — les résultats sont des écarts à une référence commune,\\
pas des prévisions. Chaque conclusion porte un statut : robuste, conditionnelle ou non concluante.\\[22mm]
{\color{gristexte}Dépôt : \texttt{vjwkjw26wk-dot/Pr-sidentielle-}, branche \texttt{simulation-globale}.\\
Données et scripts : \texttt{labo/fiches/G}, \texttt{rapport\_A1}.}
\end{minipage}
\restoregeometry
\end{titlepage}
\pagenumbering{roman}
\tableofcontents
\clearpage
\pagenumbering{arabic}
```
