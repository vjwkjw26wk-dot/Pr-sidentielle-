# Phase 2 — Audit transversal : demande, offre, capacités, investissement, fermeture (13 déc. 2026)

Aucune équation, aucun paramètre ni aucun résultat publié n'a été modifié. Tests : `a201_fermeture_demande.py`
(résultats `resultats/a201_fermeture_demande.csv`), configuration pG2, régime R2, effort de la référence imposé ;
variante « Z figé » obtenue par `env.spec["fermeture_variantes"] = "aucune"` (Z des variantes égal à celui de la
référence), avec contrôle que la référence est strictement inchangée.

## A. Synthèse exécutive

1. **La fermeture de moyen terme Z détermine l'essentiel des écarts de dette entre programmes.** Dette 2046, Z
   endogène / Z figé : Mélenchon +22 / −51 points ; Le Pen +22 / +8 ; Philippe −10 / +15. Z atteint −6,0 % du PIB
   (Mélenchon), −2,1 % (Le Pen), +2,2 % (Philippe). Ce n'est pas une erreur de code : c'est la conséquence d'un
   choix structurant (Z ramène le chômage vers u*), mais il pèse plus que tout autre paramètre.
2. **Ce que Z fait concrètement.** Z est une demande « de fermeture », sans agent économique, ajoutée (ou retirée) à
   la consommation des ménages (pG2 : 100 % consommation, assiette de TVA comprise) jusqu'à ce que le chômage rejoigne
   u*. Elle neutralise les chocs de demande à long terme et réalise les chocs d'offre. Sans Z, le modèle ne converge
   pas : après un choc de productivité de +1 %, le chômage reste +0,27 point au-dessus en 2046 ; après une hausse de la
   dépense publique, −0,51 point en dessous. Les stabilisateurs propres au modèle (salaires → prix → compétitivité ;
   règle de la BCE) sont trop faibles pour assurer seuls le retour à l'équilibre : Z remplace des mécanismes absents.
3. **u* est la variable pivot.** Les programmes déplacent u* (écart permanent) : Mélenchon +2,24 points (coin
   socio-fiscal +0,97 %, SMIC relatif +1,19 %, chômage structurel de la traduction), Philippe +0,92 (coin +2,2 % : hausse
   de 25 Md€ des cotisations employeurs), Le Pen ≈ 0. Avec β = 0,018 (Mésange) et Σ = 1, un point de coin socio-fiscal
   déplace u* de 0,55 point. Z impose ensuite ce u* à l'économie. La chaîne « coin, SMIC → u* (β, Σ) → Z » est le
   mécanisme le plus déterminant du simulateur et le moins directement estimé.
4. **La production suit la demande sans contrainte de capacité.** Les prix industriels ne réagissent pas au taux
   d'utilisation des capacités (retiré : non significatif), les importations non plus (élasticité nulle) ; seuls les
   prix des branches non industrielles réagissent à l'écart de production (0,10 par point). L'offre ne s'impose que
   par le chômage, via Z.
5. **L'investissement n'est pas défaillant.** Élasticité de long terme du capital à la production 1,2 (équation
   estimée) ; s'il bouge peu dans les tests, c'est que la production marchande augmente peu durablement.
6. **Biais de comparaison.** Le dispositif est asymétrique par construction : les programmes de demande ou qui
   relèvent u* (Mélenchon) sont pénalisés par Z ; les programmes d'offre (Philippe : âge de départ, 37 heures) sont
   réalisés par Z. Ce n'est pas un biais politique mais une hypothèse de théorie économique (l'offre détermine le long
   terme) dont l'intensité et le canal (demande fantôme taxée) sont discutables.

## B. Registre des problèmes

| Id | Prio | Module, fichiers | Mécanisme actuel | Constat, preuve | Nature | Importance | Effets sur les programmes | Options | Recommandation |
|---|---|---|---|---|---|---|---|---|---|
| AUD-01 | P1 (arbitrage) | M8 fermeture (`m8_modele.py` l. 1104-1126), `m23` RHO_CONF | Z intégral sur l'écart (u − u*) en écart à la référence, vitesse ρ, part φ par l'emploi public | Z −6 % à +2 % du PIB ; dette 2046 changée de −73 (Mélenchon) à +25 points (Philippe) entre Z endogène et figé | Incertitude (hypothèse structurante) | Très élevée | Détermine le niveau et l'ordre des dettes | voir arbitrage C1 | C1 |
| AUD-02 | P1 (arbitrage) | Z comptable (`fermeture_comptable` secteurs_total, `fermeture_part_investissement` 0, `routage_flux`) | Z = consommation des ménages, taxée (TVA), financée par leur épargne | Demande fantôme taxée : −6 % du PIB de consommation pour Mélenchon ≈ −0,9 point de PIB de recettes par an (ordre de grandeur) | Simplification à fort effet | Élevée | Amplifie la dette des programmes à Z négatif | C2 | C2 |
| AUD-03 | P1 (arbitrage) | u* : `_deplacement_ws`, SIGMA_W = 1, β = 0,018, `decalage_ustar` | u* = base + (Σ·Δcoin + SMIC relatif)/β | Δu* +2,24 (Mélenchon), +0,92 (Philippe) ; β estimé v1.2 = 0,044 divise par 2,4 | Incertitude empirique | Très élevée | Mélenchon et Philippe | C3 | C3 |
| AUD-04 | P1 | Stabilisateurs endogènes (salaires-prix-compétitivité, BCE) | Sans Z, pas de convergence en 20 ans | Choc de productivité : chômage +0,27 en 2046 sans Z ; dépense publique : −0,51 | Mécanismes manquants (taux réels nationaux, change de l'euro, effets d'encaisse) | Élevée | Tous | Expliciter un canal de rappel (C1-b) | lié à C1 |
| AUD-05 | P2 | Capacités (`tension_prix` aucune, `MU_IMPORT` 0, `_tuc`) | Production = demande ; pas de goulots sur prix industriels ni importations | Retrait justifié statistiquement (0,001 ± 0,001) mais aucun canal de capacité | Simplification | Moyenne | Programmes de demande (Mélenchon) : pas d'inflation ni d'importations de goulots | Sensibilité MU_IMPORT > 0 [L] | Test de sensibilité, pas de changement central |
| AUD-06 | P2 | Potentiel CES : VA non marchande incluse sans écart | Une hausse de dépense publique relève le « potentiel » (+0,64 % en 2028) | Lecture de l'écart de production faussée pour les chocs de G ; κ prix sous-estime la tension | Simplification (convention FR-BDF) | Faible à moyenne | Mélenchon (dépense publique) | Publier un écart de production marchand | Indicateur supplémentaire |
| AUD-07 | P2 | Investissement (`di`, m7) | ECM : accélérateur, capital, coût d'usage ; pas de terme de rentabilité ni de TUC | Élasticité LT K/Q = 1,2 ; réponse faible car production marchande peu durable | Simplification assumée | Faible | — | Aucune | Conserver |
| AUD-08 | P2 | Change de l'euro | Prix d'importation et demande mondiale exogènes, en euros | Le change de l'euro n'est pas absent : il est exogène et implicite (projections zone euro) ; aucune réaction aux chocs | Reclassement (cartographie) | Faible pour les programmes (France ≈ 20 % de la zone) | — | Variante d'appréciation/dépréciation de l'euro | Reclasser « exogène implicite » + variante |
| AUD-09 | P2 | OKUN = 1,5 (conversion écart de chômage → Z) | Calibré | Pondère la taille de Z | Incertitude | Moyenne | Proportionnelle à Z | Sensibilité 1,2-2,0 | Sensibilité |
| AUD-10 | Règle | Tests (`configuration_active`) | La configuration est rétablie à chaque simulation | Un test antérieur (L6-02, mécanismes désactivés par M8.SPEC) était sans effet ; tests de fermeture faits via env.spec | Anomalie de méthode | — | — | Règle : modifier env.spec, contrôler la référence | Appliquée |

## C. Arbitrages à soumettre

### C1 — Rôle de la fermeture Z (AUD-01, AUD-04)
Situation : Z intégral, pleine fermeture vers u* (ρ = 0,20, demi-vie ≈ 5 ans), ρ testé 0,10-0,35.
Options :
- a) **Conserver Z pleine** (théorie : l'offre détermine le long terme ; données D5 : demi-vies de 1 à 4 ans).
  Avantage : cohérence de long terme, résultats publiés inchangés. Inconvénient : Z est un canal sans agent qui
  porte l'essentiel des écarts de dette.
- b) **Remplacer progressivement Z par des canaux explicites** : taux d'intérêt réels nationaux (prime + crédit,
  déjà partiellement dans m42), compétitivité-prix (élasticités m40), effets de richesse ; Z résiduel. Avantage :
  mécanismes identifiables et testables. Inconvénient : chantier lourd (plusieurs semaines), risque de non-convergence.
- c) **Fermeture partielle** (Z bornée ou part ψ de l'écart seulement, existe : `fermeture_variantes` « bornee ») avec
  publication systématique des deux bornes (Z endogène / Z figé). Avantage : simple, montre l'incertitude.
  Inconvénient : ψ non identifié empiriquement.
Recommandation : **a) au central, assortie d'une publication systématique de la variante Z figé et de la
décomposition de la dette due à Z** ; b) comme chantier de fond si le simulateur doit être pérenne. Raison : les
données (D5) soutiennent un retour vers l'équilibre en quelques années ; le problème est moins l'existence de Z que
son canal (C2) et le niveau de u* (C3).

### C2 — Canal comptable de Z (AUD-02)
Situation : Z = consommation des ménages taxée.
Options : a) actuel ; b) **Z sans incidence fiscale directe** (hors assiette de TVA ; financement par l'épargne
conservé) ; c) Z réparti selon les canaux de rappel supposés (investissement 40 %, exportations nettes, consommation),
avec leur fiscalité propre ; d) Z dans les exportations nettes (compétitivité implicite).
Conséquences attendues : b) réduit l'écart de dette de Mélenchon et de Le Pen et l'avantage de Philippe (ordre de
grandeur : jusqu'à 10-15 points pour Mélenchon en 2046, à mesurer) ; c) dépend de la clé.
Recommandation : **c) avec la clé 60/40 consommation-investissement (sans création de capital, configuration déjà
testée pE8_zf/pG2_zf : −6 points de dette pour Mélenchon) et b) en variante**, pour ne pas faire porter à une
variable de bouclage une assiette fiscale pleine. Décision à toi : c'est un choix de représentation.

### C3 — Pente de la courbe de salaire et u* (AUD-03)
Situation : β = 0,018 (Mésange), Σ = 1 ; u* très sensible au coin et au SMIC.
Options : a) Mésange (actuel) ; b) β = 0,044 (estimation française v1.2) ; c) moyenne pondérée et publication des
deux ; d) réestimer β et Σ sur données françaises récentes (lot dédié).
Conséquences : b) Mélenchon −12, Philippe −11 points de dette en 2046 ; Le Pen inchangé ; baisses de prélèvements
sur le travail moins efficaces (MVPF divisés par ~3).
Recommandation : **c) à court terme (publier les deux, l'émulateur les pondère déjà 0,5/0,5), d) comme chantier P1**
car c'est le paramètre le plus influent et le moins estimé.

### C4 — Capacités de production (AUD-05)
Options : a) statu quo ; b) sensibilité MU_IMPORT (goulots → importations) et κ prix ; c) réintroduire le TUC
industriel avec bornes. Recommandation : **b)** (test, sans changement central) : l'effet statistique n'est pas
établi sur données françaises.

## D. Plan de correction proposé (après arbitrage)

- **P0** : aucune erreur de code compromettant les résultats n'a été trouvée sur ces axes (les erreurs de la semaine
  ont été corrigées : P0-37H, L6-01, L6-02, clés de cache). Règle de méthode AUD-10 appliquée.
- **P1** : C2 (canal de Z) → C3 (β : publication double puis réestimation) → C1-a renforcé (variante Z figé et
  contribution de Z dans la décomposition de la dette, `l802`) → AUD-04 (expliciter les canaux de rappel, lot de fond).
- **P2** : AUD-05 (sensibilité capacités), AUD-06 (écart de production marchand), AUD-08 (variante de change de
  l'euro), AUD-09 (sensibilité Okun).
Dépendances : C2 et C3 modifient Z ; recalculer ensuite décomposition de dette, émulateur, MVPF et fronts.
Non-régression : p5 (`non_regression.py`), pG2 inchangé tant que l'arbitrage n'est pas rendu ; toute variante dans
une configuration nouvelle (pH*), traductions contrôlées (L8-TRAD).

## Données et questions hors de portée

Aucune estimation française de β et Σ postérieure à Mésange 2017 dans le dépôt ; aucune donnée de taux d'utilisation
reliée aux importations ; vitesse de retour à l'équilibre identifiée seulement sur l'agrégat (D5) ; le modèle ne peut
pas dire par quel canal réel (prix, taux, change) l'économie française reviendrait vers u*.
