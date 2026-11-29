# Avant-propos {.unnumbered}

Ce rapport compare les conséquences économiques et budgétaires des programmes de Jean-Luc Mélenchon (La France
insoumise), Marine Le Pen (Rassemblement national) et Édouard Philippe (Horizons) pour l'élection présidentielle de
2027, à l'aide d'un modèle macroéconométrique de la France construit à partir de données publiques.

Il a deux ambitions. La première est de donner des ordres de grandeur **vérifiables et contestables** : chaque
résultat vient d'un code ouvert, de données publiques et d'hypothèses écrites. La seconde est **pédagogique** : le
rapport explique les mécanismes au moment où ils servent, afin que le lecteur puisse suivre le raisonnement et juger
par lui-même de ce qu'il vaut.

**Comment le lire.** Le chapitre \ref{sec:intro} pose la question et présente les programmes ; le chapitre
\ref{sec:mecanismes} rassemble les notions économiques nécessaires ; les chapitres \ref{sec:modele} à \ref{sec:europe}
expliquent le modèle, la traduction des programmes et les mécanismes ; les chapitres \ref{sec:resultats} à
\ref{sec:incertitudes} présentent les résultats et leur robustesse ; le chapitre \ref{sec:conclusion} conclut. Un
lecteur pressé peut lire le chapitre \ref{sec:intro}, la vue d'ensemble du chapitre \ref{sec:resultats}, puis le
chapitre \ref{sec:conclusion}. Quatre types d'encadrés jalonnent le texte : **Notion** (définition et mécanisme),
**Comment lire** (mode d'emploi d'un résultat), **À ne pas sur-interpréter** (limite importante), **Audit** (anomalie
corrigée).

**Ce que le rapport n'est pas.** Ni une prévision, ni une évaluation de la désirabilité des programmes, ni un
chiffrage officiel. Une hypothèse de modélisation n'est jamais un engagement d'un candidat ; les trois programmes sont
traités avec les mêmes règles, les mêmes indicateurs, les mêmes horizons et les mêmes conventions graphiques.

**Version.** Version 1.1 du 25 novembre 2026, après audit scientifique complet de la version 1.0. Trois volumes
l'accompagnent : *Audit scientifique du modèle* (anomalies, corrections, comparaison avant/après), *Guide de lecture*
(quelques pages), et les annexes du présent volume (équations, paramètres, corpus, tableaux exhaustifs, reproduction).
Les figures et les données qui les produisent sont dans le dépôt du projet (`rapport_v11/figures`,
`rapport_v11/donnees`) et se régénèrent par `python3 rapport_v11/generer.py`.
