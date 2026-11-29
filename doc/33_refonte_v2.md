# 33 — Refonte v2 : bilan d'étape (29 novembre 2026)

Branche `refonte-v2`, créée à partir de `labo` (commit 0d98bf3, référence v1.2) ; 5 commits. Le code n'a pas été poussé
(accès en écriture au dépôt refusé dans cette session) : il est remis sous forme de *bundle* git.
Configuration de référence **inchangée** : `p4` reproduit exactement le banc v1.2, programmes compris (écart 0).
Nouvelle configuration : **`p5`** (marché du travail endogène) ; variante `p5_beta044` (pente v1.2 de la courbe de salaire).

## 1. Architecture obtenue

```
 M1 / Insee ──► M30 POPULATION ACTIVE (point d'entrée unique)
                 base + composantes {démographie, retraites, participation, migrations, autres} + contrôle
                 └─ dépenses d'éducation et de santé par usager (variantes démographiques)
 M31 MARCHÉ DU TRAVAIL  : coin socio-fiscal (cotisations, CSG), SMIC (part permanente, diffusion, composition)
                 │  Σ = déplacement de la cible de long terme du coût salarial
 M8  courbe de salaire WS implicite : u* = u_b + Σ/β,  β = γ/λ = 0,018 (p5)        ← u* ENDOGÈNE
     fermeture des VARIANTES en écart à la référence, sur (u − u*) ; θ supprimé     ← plus de convergence vers un u* fixé
     référence : calibration inchangée (Z de référence repris tel quel)
 M23 environnements p4 / p5 / p5_beta044 ; M25 traductions ; banc étendu
```

## 2. Modules

| Module | Action | Contenu |
|---|---|---|
| M8 | modifié (interrupteur `marche_travail`) | u* endogène ; `fermeture_ecart` ; défaut = v1.2 à l'identique |
| M7 | modifié | pente γ lue à l'estimation (p5 : −0,0019 ; λ ré-estimé −0,107) |
| M23 | modifié | configurations p5, p5_beta044 ; RHO_V2 = 0,10 ; trajectoire de référence transmise aux variantes |
| M30 | **créé** | population active unifiée ; IMM-01 ; dépenses par usager (IMM-03 partiel) |
| M31 | **créé** | hypothèses du marché du travail sorties de la traduction |
| M29, M15, M9 (via `executer`) | branchés sur M30 | plus d'ajouts directs à la population active |
| `executer.py` | assaini (partiel) | cotisations, CSG, SMIC en paramètres du modèle (p5) ; reste : `labo/registre_traduction_v2.md` |
| `phase32/exp_src` | conservé | copie archivée utilisée seulement par les scripts de la phase 3.2 (hors chaîne d'exécution) |

## 3. Améliorations économiques et justification

1. **MAC-04 (cotisations).** Le chômage structurel répond désormais au coin socio-fiscal. Choix de spécification : la
   courbe WS est déjà implicite dans l'équation estimée (pente γ/λ) ; on lui ajoute le coin avec σ_W = 1 (Mésange 2017)
   plutôt qu'une courbe de Phillips pure, qui annulerait par construction tout effet de long terme. La pente β est
   recalibrée sur Mésange (0,018), car le γ de la v1.2 (−0,004) n'était pas identifié (l'estimation libre a le mauvais
   signe).
2. **MAC-03 (choc d'actifs).** Diagnostic A1 : sans Z, aucune contrainte d'offre ; l'anticipation θ donnait au PIB une
   réponse dix fois trop rapide. Les variantes se ferment maintenant sur l'écart de chômage au u* endogène, sans θ, en
   écart à la référence ; ρ = 0,10 est calibré sur Mésange.
3. **IMM-01.** Population active reliée à la démographie (variante Insee « solde migratoire haut » : +1,2 M d'actifs
   en 2040, conforme aux ordres de grandeur Insee) ; dépenses d'éducation et de santé par usager pour ces variantes.
4. **Retraites.** Maintien dans l'emploi des seniors (k = 0,89, estimé sur 2010-2019) conservé comme mécanisme explicite.
   La part restante est absorbée par le marché du travail ; une première version qui la mettait en chômage structurel
   permanent a été écartée faute de preuve de persistance.

## 4. Tests et confrontations

- **Non-régression :** p4 identique au banc v1.2 (écart 0, programmes compris). Tests hérités 27/27. Nouveaux tests
  `tests/test_refonte_v2.py` : 6 réussis, 1 échec attendu documenté (critère d'absorption de MAC-03).
- **Confrontation à Mésange** (PIB normalisé, horizons 1 / 5 / 10 / 19 ans ; détail : `labo/banc/rapports/refonte_v2.md`) :

| Choc | v1.2 | v2 (p5) | Mésange 2017 |
|---|---|---|---|
| Cotisations employeurs | 0,69 / 0,56 / 0,30 / 0,10 | 0,71 / 1,22 / 1,30 / 1,21 | 0,20 / 0,97 / 1,29 / 1,73 (LT) |
| Population active −1 % | 0,00 / 0,69 / 0,77 / 0,84 | 0,00 / 0,46 / 0,74 / 0,89 | 0,04 / 0,23 / — / 0,88 (LT) |
| TVA (hausse) | −0,45 / −0,53 / −0,34 / −0,05 | −0,45 / −0,55 / −0,33 / +0,06 | −0,32 / −0,81 / −0,78 / −0,70 |
| Investissement public | 0,66 / 0,77 / 1,13 / 2,08 | 0,66 / 0,65 / 0,74 / 1,44 | 1,31 / 0,93 / 0,57 / 0,22 |

  Écarts expliqués :
  - cotisations à 1 an : le coût est répercuté tout de suite ;
  - TVA à long terme : la cible salariale n'est pas déflatée par les prix à la consommation, donc pas d'effet sur u* ;
    Mésange garde un effet durable par d'autres canaux, à instruire ;
  - investissement public : l'effet d'offre du capital public (élasticité 0,08) est présent dans le modèle et absent de
    Mésange.
- **Robustesse p5** (`labo/fiches/MAC/resultats/robustesse_p5.csv`) : signes identiques sous BCE et prime, fermeture
  lente ou rapide, sans règle budgétaire et avec β = 0,044. **Le paramètre décisif est β** : effet de long terme des
  cotisations sur le PIB de 0,64 % (β = 0,018) contre 0,20 % (β = 0,044) pour 16 Md€. La règle de la BCE ne change
  presque rien (poids de la France dans la zone).
- **Critère d'arrêt appliqué :** recalculer les pensions sur les salaires simulés n'apporterait que 0,01 à 0,02 point de
  PIB à 5-10 ans (0,07 à 19 ans). Développement non engagé (`pensions_endogenes_test.csv`).

## 5. v1.2 → v2 : programmes (lecture A, traductions v1.2, R2 figé)

PIB à 5 / 10 / 20 ans (%) ; chômage (points) ; dette (points de PIB).

| Candidat | PIB v1.2 | PIB v2 | Chômage v1.2 | Chômage v2 | Dette v1.2 | Dette v2 |
|---|---|---|---|---|---|---|
| Mélenchon | +0,37 / −1,60 / −2,16 | +0,82 / −2,07 / −3,63 | −3,24 / −1,50 / −0,21 | −3,54 / −1,74 / +0,29 | −17,6 / −31,0 / −57,1 | −17,1 / −27,0 / −40,2 |
| Le Pen | −1,95 / −2,89 / −3,64 | −1,07 / −2,32 / −3,62 | −1,84 / −1,65 / −1,08 | −2,27 / −2,24 / −1,35 | −0,3 / −1,6 / −3,3 | −1,6 / −4,4 / −5,3 |
| Philippe | +1,20 / +2,71 / +4,38 | −0,51 / +1,07 / +3,16 | +2,55 / +2,52 / +1,78 | +3,48 / +3,92 / +3,21 | +4,6 / +9,0 / +16,8 | +5,6 / +11,3 / +17,2 |

**Classements :**
- **PIB à 5 ans :** l'ordre change. v1.2 : Philippe, Mélenchon, Le Pen. v2 : Mélenchon, Philippe, Le Pen.
- **PIB à 10 ans :** ordre inchangé (Philippe, Mélenchon, Le Pen).
- **PIB à 20 ans :** Mélenchon et Le Pen sont à égalité en v2 (−3,63 / −3,62).
- **Dette :** ordre inchangé à tous les horizons.
- **Chômage à 20 ans :** l'effet du programme Mélenchon change de signe (−0,21 → +0,29).

**Origine des écarts :** sans l'anticipation θ, les mesures d'offre (âge, durée du travail, postes publics) n'augmentent
plus la demande immédiatement. Philippe perd 1,7 point de PIB à 5 ans ; son chômage est plus élevé et plus durable. Les
mesures de coût du travail ont désormais un effet durable. Ces changements découlent des mécanismes, pas d'un ajustement
sur les résultats.

## 6. Limites restantes et mécanismes expérimentaux

1. **V2-01 : Z reste le principal canal de rééquilibrage** (≈ 0,7 pt de PIB pour −1 % d'actifs à 19 ans). Il est
   maintenant publié, dirigé vers un u* endogène et calibré, mais ses canaux ne sont pas explicités (élasticités-prix du
   commerce faibles).
2. **V2-02 : les réformes de l'âge légal ne réduisent pas la dette** (+1,2 pt en 2046 pour 65 ans, en v1.2 comme en v2).
   À expliquer avant toute publication sur les retraites.
3. **Absorption des chocs d'actifs plus lente** que le critère fixé (73 % à 19 ans) : consigné comme non atteint.
4. **Hypothèses non transférées dans un module :** incidence de l'IS et des impôts de production sur les salaires,
   répercussion de la TVA, formation, R&D, capital public (`labo/registre_traduction_v2.md`).
5. **Non traités :**
   - recettes progressives (V2-03) ;
   - couplage micro-macro bidirectionnel et indicateurs par génération ;
   - richesse des ménages et cohérence stock-flux ;
   - carrières hétérogènes (RET-01) ;
   - productivité endogène (reste expérimentale).
6. **Référence p5 recalibrée :** années observées identiques à p4 ; en 2046, prix +0,8 % et dette −8,6 points par rapport
   à p4. La pente plus faible de la courbe de salaire modifie l'inflation au-delà de l'horizon du FMI. Les écarts de
   programmes, mesurés au sein d'une même configuration, n'en dépendent pas directement.

## 7. Indispensable avant une nouvelle publication comparative

1. V2-02 (solde des réformes d'âge).
2. Expliciter ou borner Z : élasticités du commerce, part de Z dans chaque résultat publiée.
3. Fourchettes sur β (0,018-0,044) dans toute publication sur les mesures d'offre.
4. Relecture des traductions des programmes avec les nouveaux paramètres du marché du travail (SMIC, coin, CSG).

## 8. Feuille de route suivante (par impact)

1. V2-02 et V2-01 (crédibilité des résultats sur les retraites et l'offre).
2. IS et impôts de production par la règle de prix (coût du capital) au lieu de la cible salariale.
3. Recettes progressives : élasticités calées sur M4.
4. Couplage micro-macro par agrégats aux années jalons, avec repondération M1 et indicateurs par génération.
5. Intégration de M29 au central (débloquée par M30 et p5), puis RET-01.
6. Richesse des ménages, puis productivité endogène (expérimental).
