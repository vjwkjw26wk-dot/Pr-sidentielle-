```{=latex}
\appendix
\renewcommand{\chaptername}{Annexe}
\titleformat{\chapter}[display]{\sffamily\bfseries\color{bleu}}{\large\MakeUppercase{Annexe} \thechapter}{4pt}{\Huge}
```

!!INCLURE:../etude/chapitres/04_equations.md!!

!!INCLURE:../etude/chapitres/91_annexe_b.md!!

!!INCLURE:../etude/chapitres/05_donnees.md!!

!!INCLURE:../etude/chapitres/90_annexe_a.md!!

## Paramètres ajoutés par la version 1.1 (audit)

| Paramètre | Basse | Centrale | Haute | Statut | Code |
|---|---|---|---|---|---|
| Additionnalité nette de l'investissement hors APU | 25 % | 50 % | 100 % | [H] | `simulateur/executer.py`, `HORS_APU` |
| Montée en charge de l'investissement hors APU | 5 ans | 3 ans | immédiate | [H] | idem |
| Élasticité de la production au capital (hors APU) | 0 | 0 | 0,08 | [L] | idem |
| Part de l'investissement additionnel réalisée par des emprunteurs des APU | — | 0 | — | [H], variantes 50 % et 100 % (v1.1b : sur la part additionnelle) | `AUDIT["requalification"]` |
| Collecte effective des 100 Md€ | — | 100 % | — | [H], variante 50 % | `AUDIT["hors_apu_mobilisation"]` |
| Coût des bonifications et pertes à la charge de l'État | — | 0 | — | [H], variante 1 % de l'encours par an | `AUDIT["hors_apu_cout_encours"]` |
| Durée d'amortissement des prêts du pôle | — | 20 ans | — | [H] (encours, classement de l'organisme) | `AUDIT["hors_apu_maturite"]` |
| Érosion des prélèvements sur les entreprises | 5 % | 15 % | 40 % | [H] | `RECETTES_CIBLEES` |
| Érosion des prélèvements sur la finance | 10 % | 30 % | 60 % | [L] | idem |
| Érosion de la taxe sur les patrimoines > 100 M€ | 10 puis 15 % | 25 puis 35 % | 50 % | [L] (ISF, M13) | idem |
| Non-réalisation de la lutte contre la fraude (montée 3 ans) | 0 % | 25 % | 50 % | [H] | idem |
| Élasticité de la production par tête à la durée du travail | 0,15 | 0,30 | 0,70 | [H] | `ELAST_PRODUCTION_HEURES` |
| OAT de la référence | 3,82 % dès 2029 | 4,89 % maintenue | — | [D] dernier mois observé ; variantes | `G.variante_oat` |
| OAT, convergence de long terme | — | — | 4 % en 2036 | [L] convention de la Commission européenne | idem |

# Corpus des programmes et règles de traduction {#sec:annexe-corpus}

Corpus arrêté au 24 novembre 2026 (`src/m27_corpus.py`). Montants en Md€ par an, signe du point de vue des finances
publiques (+ : recette ou économie). « Simulée » : oui (montant et canal), partiel (canal identifié, montant ou
périmètre incertain), non (mesure sans canal). Les sources (adresses complètes) figurent dans le code et en annexe
\ref{sec:annexe-d}.

## Jean-Luc Mélenchon (LFI)

```{=latex}
\begin{scriptsize}
```

!!TAB_CORPUS_MELENCHON!!

```{=latex}
\end{scriptsize}
```

## Marine Le Pen (RN)

```{=latex}
\begin{scriptsize}
```

!!TAB_CORPUS_LE_PEN!!

```{=latex}
\end{scriptsize}
```

## Édouard Philippe (Horizons)

```{=latex}
\begin{scriptsize}
```

!!TAB_CORPUS_PHILIPPE!!

```{=latex}
\end{scriptsize}
```

## Objectifs budgétaires de la lecture B

| Candidat | Objectif annoncé | Cible retenue | Composition de l'effort [H] |
|---|---|---|---|
| LFI | réduction du déficit, stabilisation de la dette en un quinquennat | solde stabilisant le ratio de dette en 2032, calculé dans le modèle | impôts des ménages |
| RN | déficit à 3 % du PIB en 2030 | −3 % en 2030, tenu ensuite | 60 % consommation publique, 40 % prestations |
| Horizons | déficit sous 2,5 % du PIB en fin de quinquennat | −2,5 % en 2032, tenu ensuite | 2/3 prestations, 1/3 consommation publique |

# Tableaux exhaustifs des résultats {#sec:annexe-tableaux}

## Lecture B, scénario central

!!TAB_COMPARATIF_B!!

## Toutes les simulations de la lecture A (10 et 20 ans)

```{=latex}
\begin{footnotesize}
```

!!TAB_VARIANTES!!

```{=latex}
\end{footnotesize}
```

## Mesures isolées (version 1.1, scénario central)

Chaque mesure simulée seule, écarts à la référence. La somme des mesures isolées diffère du programme complet
(interactions).

```{=latex}
\begin{footnotesize}
```

!!TAB_MESURES!!

```{=latex}
\end{footnotesize}
```

## Lecture B, versions 1.0 et 1.1

!!TAB_AVANT_APRES_B!!

Les trajectoires annuelles 2027-2046 de toutes les simulations (26 indicateurs) sont dans
`phase8/resultats/<candidat>.pkl` ; les données de chaque figure dans `rapport_v11/donnees/<figure>.csv`.

!!INCLURE:../etude/chapitres/98_annexe_g.md!!

!!INCLURE:../etude/chapitres/97_annexe_f.md!!

## F.5 Tests ajoutés par la version 1.1

`tests/test_audit_v11.py` (9 tests) : reproduction exacte des résultats 1.0 avec les drapeaux de la version 1.0 pour
les mesures modifiées (L03, L13, L33, H06, P04) ; additionnalité (l'effet de l'investissement hors APU croît avec
l'additionnalité ; aucun coût ex ante pour le solde sans requalification) ; érosion (une recette ciblée rapporte moins
que son montant annoncé) ; heures supplémentaires (la baisse des prix de la version 1.0 est réduite) ; identité de la
dette (dette − dette passée = − solde, à $10^{-6}$ près). En outre, la campagne 1.1 reproduit **exactement** (écart
maximal nul) les lectures A et B de la campagne 1.0 des trois candidats lorsque les traductions 1.0 sont utilisées
(simulations `A_v10` et `B_v10`).

# Limites et mécanismes non modélisés {#sec:annexe-h}

| Priorité | Mécanisme | Mesures concernées | État en version 1.1 | Conséquence |
|---|---|---|---|---|
| 1 | Réaction des taux souverains aux programmes (prime, crédibilité) | tous | variante « BCE + prime » et « tension » seulement | gains de dette des programmes inflationnistes ou dépensiers surestimés dans le scénario central |
| 2 | Financement, classement comptable et effet d'offre de l'investissement hors budget | LFI | additionnalité 50 %, montée 3 ans, requalification et effet d'offre en variantes | incertitude majeure sur le diagnostic budgétaire de LFI |
| 3 | Ajustement de l'emploi aux chocs de population active | réformes des retraites | ajustement lent | écarts de chômage de long terme surestimés |
| 4 | Paramètres fins des retraites (régimes, surcote, minima, réversion) | trois candidats | moyennes par génération | coûts approchés |
| 5 | Piliers de capitalisation | RN, Horizons | non chiffrés | non simulés |
| 6 | Composition des économies non ventilées | RN, Horizons | lecture B avec composition [H] et quatre variantes à instrument unique | incertitude forte |
| 7 | Heures supplémentaires : part des salariés concernés | Horizons | durée portée à 37 h pour tous [H] ; heures rémunérées (v1.1) | effet probablement surestimé en ampleur |
| 8 | TVA et prix de l'énergie par produit | RN, LFI (blocage des carburants) | taux normal équivalent | répartition approchée |
| 9 | Durée d'indemnisation du chômage, accompagnement du RSA | Horizons, LFI | montants seulement | retour à l'emploi non représenté |
| 10 | Effets de richesse et marché du logement | impôts sur le patrimoine, taux | absents | effets des taux sous-estimés |
| 11 | Incertitude et confiance | tous | absentes | coûts de court terme des ruptures sous-estimés |
| 12 | Productivité endogène (éducation, innovation, organisation de l'État) | tous | capital public et R&D seulement | réformes structurelles non évaluées |
| 13 | Économie européenne et change | tous | chocs exogènes, BCE | pas d'entraînement des partenaires |
| 14 | Distribution dynamique et générationnelle | tous | statique, partielle | répartition incomplète |

!!INCLURE:../etude/chapitres/92_annexe_d_bibliographie.md!!

## D.5 Références ajoutées par la version 1.1

- Capelle-Blancard, G. et Havrylchyk, O. (2016), « Incidence of a Financial Transaction Tax: Evidence from France »,
  *Economic Journal*, 127(605).
- Colliard, J.-E. et Hoffmann, P. (2017), « Financial Transaction Taxes, Market Composition, and Liquidity »,
  *Journal of Finance*, 72(6).
- Commission européenne (2024), *Debt Sustainability Monitor 2023*, Institutional Paper 271 (hypothèses de taux de la
  projection de la dette).
- Heckemeyer, J. et Overesch, M. (2017), « Multinationals' Profit Response to Tax Differentials: Effect Size and
  Shifting Channels », *Canadian Journal of Economics*, 50(4).
- Pisani-Ferry, J. et Mahfouz, S. (2023), *Les incidences économiques de l'action pour le climat*, France Stratégie.
- Marché des OAT, octobre-novembre 2026 : Agence France Trésor (bulletins mensuels, adjudications) ; Eurostat
  (`irt_lt_mcby_m`, critère de taux de Maastricht).

# Reproduction et mise à jour {#sec:annexe-reproduction}

## Environnement logiciel

Dépôt `vjwkjw26wk-dot/Pr-sidentielle-`, branche `audit-v1.1` (issue de `phase43`, commit gelé `8a0baf4` de la version
1.0). Python 3.13 ; numpy, pandas, scipy, statsmodels, matplotlib, OpenFisca-France 177.0.0 ; pandoc ≥ 3 et XeLaTeX.
Données : `data/raw/`, re-téléchargées automatiquement, empreintes SHA-256 dans `data/raw/_registre.json` (toutes
vérifiées pour cette version).

## Commandes

```
# environnements calibrés (une fois ; environ 40 minutes chacun)
python3 phase5/construire_environnement.py p4 part_constante
python3 phase5/construire_environnement.py p4 historique
# campagne 1.1 (environ 10 à 15 minutes par candidat)
python3 phase8/campagne_v11.py melenchon
python3 phase8/campagne_v11.py le_pen
python3 phase8/campagne_v11.py philippe
# tests de la version 1.1
python3 -m pytest -q tests/test_audit_v11.py
# figures, données des figures, tableaux, puis PDF
python3 rapport_v11/generer.py
python3 rapport_v11/assembler.py rapport audit guide
```

## Revenir à la version 1.0

Toutes les corrections sont commandées par le dictionnaire `AUDIT` de `simulateur/executer.py`. Avec
`{"hors_apu_v11": False, "recettes_v11": False, "heures_remunerees": False}`, les traductions de la version 1.0 sont
reproduites exactement. La campagne 1.0 (`phase7/resultats`) est conservée comme version témoin.

## Mettre à jour un programme

Modifier ou ajouter une mesure dans `src/m27_corpus.py` (montant, source, canal, règle [H]) ; relancer la campagne du
candidat, puis `generer.py` et `assembler.py`. Une recette nouvelle doit passer par le canal `recette_ciblee` avec
l'assiette qui lui correspond, pour recevoir la même érosion que les recettes comparables.
