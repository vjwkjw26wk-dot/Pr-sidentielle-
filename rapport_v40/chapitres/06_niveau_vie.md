# Niveau de vie, inégalités et générations
\label{ch:niveau}

## Effets moyens et distributifs

{{TABLE:t03_distribution}}

*Lecture dynamique (ménages suivis de 2024 à 2036, boucle de consommation).*

- *Moyen* : niveau de vie réel moyen.
- *Médian* : médiane de la population.
- *Gagnants / perdants* : personnes dont le niveau de vie réel varie de plus de ±0,5 %.
- *D1, D5, D10* : déciles de niveau de vie de 2024.
- *Pauvreté* : taux à 60 % de la médiane de la référence, en points.
- *Gini* : en centièmes.

![Effet sur le niveau de vie réel par décile de niveau de vie de 2024 (lecture dynamique en 2031 et 2036, lecture hybride en pointillés).\label{fig:deciles}](figures/f04_deciles.pdf){width=100%}

**Mélenchon** améliore le niveau de vie réel de près des trois quarts des personnes.

- Moyenne : +2,3 % en 2031 et +2,1 % en 2036. Médiane : +4,3 % et +4,2 %.
- Le gain décroît du premier décile (+6,4 % en 2031, +4,6 % en 2036) au neuvième (+1,2 à +1,5 %).
- Le dernier décile perd (−1,8 à −2,9 %).
- La pauvreté baisse de 2 à 2,4 points, et le coefficient de Gini de 1,4 à 1,5 point.
- Par rapport à la v3.0, le gain moyen est réduit d'environ 1,7 point (chapitre \ref{ch:audit}).

**Le Pen** réduit le niveau de vie moyen de 0,6 % en 2031 et de 0,8 % en 2036, de façon assez uniforme sur les
déciles : de −0,6 à −1,3 % en 2036.

- La traduction corrigée de l'immigration réduit fortement les économies de prestations. La perte du premier décile
  (−3 % dans la v3.0) disparaît presque.
- La perte vient surtout de la baisse de l'emploi et des salaires (retraite à 62 ans, économies sur l'État).
- Les ménages dont la personne de référence est inactive gagnent nettement (+11 %), par les départs anticipés à la
  retraite.

**Philippe** est proche de la neutralité en moyenne (−0,2 % en 2031, 0,0 % en 2036).

- Le premier décile perd en 2031 (−1,5 %), pendant la montée du chômage.
- Les déciles moyens gagnent légèrement en 2036.
- La pauvreté augmente de 0,6 à 0,8 point.

\begin{hypothese}{Gagnants et perdants en lecture dynamique}
Dans la microsimulation dynamique, les ménages changent de situation : emploi, chômage, retraite. Dans le monde d'un
programme, une partie des personnes perd ou trouve un emploi, ou part plus tôt à la retraite, du seul fait de
l'alignement sur l'emploi macroéconomique.

Les parts de gagnants et de perdants mêlent donc :
\begin{itemize}
\item l'effet des mesures sur des ménages dont la situation ne change pas ;
\item des changements individuels de situation.
\end{itemize}
Elles sont plus dispersées que dans une lecture statique. Les moyennes, médianes et déciles sont plus fiables que ces
parts.
\end{hypothese}

![Gagnants et perdants (% des personnes).\label{fig:gp}](figures/f06_gagnants_perdants.pdf){width=75%}

## Générations

![Effet sur le niveau de vie réel par génération de naissance de la personne de référence du ménage.\label{fig:gen}](figures/f05_generations.pdf){width=100%}

- **Mélenchon** profite surtout aux ménages jeunes : +3 % pour les générations 1985-1994, +6 % pour 1995-2009, +12 %
  pour les ménages avec enfants nés après 2010. Les générations nées avant 1965 sont proches de la neutralité, avec une
  légère perte (−0,4 à −0,7 % pour 1955-1964).
  - Dans la v3.0, cette perte était de −2 %. Elle était attribuée au retard de revalorisation des pensions, mais
    venait d'un artefact d'alignement corrigé.
  - Les retraités perdent 1,0 à 1,3 % : leurs pensions sont indexées sur les prix et ne suivent pas les salaires.
- **Le Pen** pèse surtout sur les générations 1965-1984 (−1,6 à −2,6 %), celles qui sont en emploi au moment des
  économies et de la hausse du chômage. Les ménages avec jeunes enfants gagnent légèrement.
- **Philippe** pèse en 2031 sur les ménages avec jeunes enfants (−3,7 %) et sur la génération 1965-1974, qui atteint
  62-64 ans pendant la montée de l'âge légal.

{{TABLE:t04_groupes}}

*Effet sur le niveau de vie réel en 2036 (%), selon la situation de la personne de référence du ménage.*
