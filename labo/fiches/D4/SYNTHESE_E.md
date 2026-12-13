# Consolidation E — configuration candidate pE3 (11 déc. 2026)

Mandat de Jean (11 déc., 9 h 37) : φ = 0,25 central provisoire (0 et 0,5 en scénarios, 1 en stress test), documenté et
sans double compte ; recalibrage de Z ; demande mondiale, compétitivité hors prix, cohérence extérieure et financière ;
comparaisons (trois programmes, R2 et règle d'or, chocs standards, avec et sans Z) ; avancer sans arbitrage à chaque
jalon, en documentant les conventions provisoires. p13 et pC5 inchangées (non-régression p5 : écart 0,0).

Détail : `RAPPORT.md` (φ, D4), `../D5/RAPPORT.md` (ρ), `../D6/RAPPORT.md` (commerce), `resultats/e_synthese.md`
(tableaux complets), scripts `e1_comparaison.py`, `e_reference.py`, `e_synthese.py`.

## Configurations

| Config. | Contenu (cumulatif) |
|---|---|
| pC5 | candidate précédente (inchangée) |
| pE1 | pC5 + φ = 0,25 + participation p = 0,65, sur l'emploi public seul (`emploi_public_strict`) |
| pE2 | pE1 + demande mondiale et tendances de commerce cohérentes (D6) |
| **pE3** | **pE2 + ρ = 0,20 (D5) — candidate provisoire** |
| pE4 | pE3 + attribution comptable de l'écart de Z aux secteurs (60 % consommation, 40 % investissement) |
| sensibilités | pE1_phi0, pE1_p0, pE1_phi50 ; pE2_dm ; pE3_r35 ; pE1_sansZ, pE3_sansZ (Z gelé à la référence) |
| stress | pD2 (φ = 1, consolidation D) |

Correction en cours de route : φ (D2) et p portaient aussi sur `emploi_additionnel`, qui contient les emplois de seniors
maintenus par les réformes de retraite (m9) et les apprentis (m37). Leur population active est déjà modélisée dans m9 :
la participation p les aurait comptés deux fois. Dans les pE, φ et p ne portent que sur l'emploi public.

## Référence (2046)

| | pC5 | pE2 / pE3 |
|---|---|---|
| Dette R2 / RD (% PIB) | 219 / 174 | 209 / 169 |
| Chômage R2 / RD (%) | 9,3 / 13,4 | 9,8 / 14,0 |
| Solde extérieur R2 (% PIB) | −14,5 | −2,9 |
| Z R2 / RD (% PIB) | 4,5 / 10,4 | 4,1 / 8,8 |
| Résidu comptable R2 / RD, après épargne S12 (% PIB) — **corrigé le 13 déc. (erreur de signe)** | +3,1 / +9,4 | +3,6 / +8,7 |

## Programmes et chocs (écart à la référence en 2046, régime R2)

Dette (points de PIB) :

| | pC5 | pE1 | pE2 | **pE3** | pE3 ρ 0,35 | pE4 | pE3 sans Z |
|---|---|---|---|---|---|---|---|
| Mélenchon | +4,8 | +1,2 | +2,1 | **+23,1** | +37,4 | +28,0 | −38,9 |
| Le Pen | +17,5 | +20,7 | +21,0 | **+25,4** | +29,2 | +26,0 | +14,5 |
| Philippe (traduction centrale) | +5,4 | +6,7 | +6,9 | **−1,8** | −8,2 | −3,2 | +23,3 |
| Philippe (traduction alternative) | −9,6 | −8,7 | −8,6 | **−19,2** | −26,7 | −21,0 | +11,9 |
| Conso. publique +1 pt PIB | +15,1 | +11,4 | +11,4 | **+15,7** | +18,3 | +16,5 | +2,8 |
| Demande mondiale +1 % | −3,1 | −3,1 | −3,4 | **−2,3** | −1,6 | −2,2 | −5,1 |
| Productivité +1 % | 0,0 | −0,2 | −0,2 | **−2,7** | −4,3 | −3,2 | +4,6 |
| Population active −1 % | −0,2 | −0,1 | +0,1 | **+5,6** | +8,6 | +6,7 | −11,3 |

Règle d'or RD (dette 2046, pC5 → pE3) : Mélenchon +5,2 → +23,4 ; Le Pen +17,3 → +24,9 ; Philippe +5,3 → −1,6 ;
Philippe alternative −9,5 → −19,1. Les écarts entre R2 et RD restent inférieurs à 1 point.

PIB / chômage pE3 (R2, 2046) : Mélenchon −3,9 % / +2,1 pt ; Le Pen −4,5 % / −0,3 pt ; Philippe +2,9 % / +0,8 pt ;
conso. publique +0,4 % / −0,2 pt ; productivité +0,75 % ; population active −1,2 %.

Le Pen, emploi (R2, 2046) : public −316 k (pC5) → −367 k (pE3) ; marchand −788 k → −1 067 k ; une grande partie vient
de la participation (les agents dont le poste est supprimé quittent en partie la population active : −0,65 actif par
poste, panel OCDE).

## Lecture

1. **La vitesse de Z (ρ) est désormais l'hypothèse la plus influente.** Passer de ρ = 0,10 à 0,20 fait passer la dette
   2046 de Mélenchon de +2 à +23 points, et celle de Philippe de +7 à −2. Mécanisme : le programme Mélenchon relève le
   chômage structurel (coût du travail) ; Z retire la demande excédentaire d'autant plus vite que ρ est élevé, ce qui
   réduit le PIB et surtout les prix (niveau des prix +2,3 % au lieu de +3,6 % en 2046), donc le PIB nominal et les
   recettes. Les données historiques situent la demi-vie entre 2 et 5 ans (ρ ≈ 0,2-0,35) ; ρ = 0,10 (9 ans) est trop
   lent ; mais aucune vitesse unique n'est identifiée.
2. **Sans Z, les conclusions s'inversent** (Mélenchon −39, Philippe +23) : les mécanismes explicites ne ramènent pas
   le chômage vers son niveau structurel après un choc permanent (un tiers de l'écart seulement). La contribution de
   Z aux résultats de moyen terme reste donc majeure ; elle n'est pas réduite artificiellement.
3. **Commerce (pE2)** : le déficit extérieur de référence passe de −14,5 à −2,9 % du PIB ; effet modeste sur les
   programmes (≤ 1 point de dette).
4. **φ et p (pE1)** : effets de quelques points, concentrés sur Le Pen (+3,2 points de dette avec φ et p, dont +0,6 pour p ; PIB −4,2 % au
   lieu de −3,4 %) et sur le choc de dépense publique.
5. **Chocs d'offre** : avec ρ = 0,20, une hausse de productivité réduit la dette (−2,7) et une baisse de population
   active l'augmente (+5,6), ce qui est le sens attendu ; avec ρ = 0,10 ces effets étaient quasi nuls à 2046.

## Anomalies restantes (classées)

1. **Dépendance à ρ** (point 1) : le résultat central des programmes de demande et de coût du travail dépend d'un
   paramètre de fermeture non identifié avec précision. À arbitrer (voir ci-dessous).
2. **Référence portée par Z** : chômage de référence 9,8 % (R2) et 14,0 % (RD) contre u* ≈ 7 % ; Z de référence
   +4,1 % (R2) et +8,8 % du PIB (RD) ; croissance de référence 0,5-0,75 %/an.
3. **Cohérence stocks-flux** : résidu de la référence RD +5,9 points de PIB en 2046, lié à la fermeture de référence
   non attribuée à un secteur ; pE4 réduit le résidu des variantes (Mélenchon −3,0 → +0,9) mais pas celui de la
   référence. La position extérieure nette n'est pas suivie en stock : les revenus primaires ne tiennent compte que des
   intérêts de la dette publique détenue à l'étranger.
4. **Commerce** : élasticité de la demande mondiale (2,46 ou 1,5) et amortissement des tendances non identifiés au-delà
   de 2025 ; exportations à 53 % du PIB en 2046 dans pE2.
5. **φ et p** : effet de long terme non identifié de façon robuste (0 à 0,5) ; p estimé en panel (0,35-1,0).
6. **Philippe** : la traduction des 50 Md€ d'aides supprimées reste l'hypothèse la plus influente pour ce programme
   (≈ 17 points de dette entre les deux traductions).
7. Rétrosimulation historique du modèle impossible avant 2023 : la vitesse de Z est validée par des réponses à des
   chocs, pas par une rétrosimulation.

## Point à arbitrer par Jean

ρ = 0,20 est retenu comme convention provisoire (cohérent avec le NAWRU, les épisodes et Mésange), conformément au
mandat d'autonomie. Mais trois conventions défendables (0,10 ; 0,20 ; 0,35) donnent des conclusions différentes
sur Mélenchon (+2 à +37 points de dette) et Philippe (+7 à −8). C'est exactement le cas où le mandat demande de
soumettre le choix plutôt que de le trancher seul.


**Erratum (13 déc. 2026)** : les résidus « après épargne S12 » de ce document étaient calculés avec une erreur de signe
(terme S12 soustrait). Valeurs corrigées dans le tableau de référence ; suite et bouclage : `../D7/RAPPORT.md`.
