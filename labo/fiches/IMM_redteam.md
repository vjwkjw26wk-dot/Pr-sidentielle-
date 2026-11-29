# Fiche IMM — Red team du module M29 (migrations) v0.1

*Contradicteur, 29 novembre 2026.* Cible : `src/m29_migrations.py`, copie de travail de 11 h 34 (commit `48b008e`
plus la correction du solde net ; SHA-256 `12fc6189c4c4f37e…`). Le module a été modifié pendant l'audit (calage de
l'emploi sur le recensement 2022, puis cohortes N2 pour le solde net) : tous les tests ont été ré-exécutés sur
cette version (`labo/fiches/IMM/redteam/resultats.txt`).
Méthode : lecture du code exécuté de m29, de M8 (`m8_modele.py`), de `m8_reference.exogenes` et de M23 ; tests de
falsification exécutés **sur m29 seul**. L'arithmétique de transmission (`programme().appliquer`) a été testée sur des
exogènes **factices** (`commun.env_factice`, sans calibration), ce qui teste le code de m29, pas M8. Le modèle bouclé
n'a pas été exécuté (contrainte de la mission) : les effets marqués « M8 requis » sont des ordres de grandeur
analytiques, à confirmer par la Confrontation.
Statut des informations : [F] fait, [E] estimation publiée, [H] hypothèse, [O] opinion (`REGLES.md` §1).

---

## Synthèse : les cinq points les plus graves

1. **IMM-RT-05. Erreur bloquante : les départs « irréguliers » produisent des NaN** dans la consommation publique
   transmise à M8. `_ajouter_departs` crée `ame_Meur` à la première année, puis `.get` renvoie NaN les années
   suivantes. Sont concernés le scénario S1 et le « paquet RN » de `scenarios.py`. Tout résultat publié pour ces
   scénarios avant correction est invalide. Test : `rt05_ame_nan.py` (NaN 9 années sur 10).
2. **IMM-RT-11 (+ RT-09). « Priorité nationale » : l'économie de 5,2 Md€ repose sur une part protégée de 35 %
   qui n'est pas défendable à droit constant.** Plusieurs textes protègent ces prestations :
   - Conseil constitutionnel n° 2024-6 RIP : 5 ans de résidence est déjà une « atteinte disproportionnée » [F] ;
   - droit de l'UE : directives 2011/98, 2003/109 et 2011/95 ;
   - accords UE-Maghreb et UE-Turquie ;
   - CEDH (Gaygusuz, Koua Poirrez).

   La restriction est en outre purement statique : l'étude danoise d'Agersnap, Jensen et Kleven (2020) montre que
   le flux net réagit nettement aux prestations (élasticité 1,3) [E]. Enfin, combinée à une réduction des entrées,
   elle compte deux fois les prestations des entrants évités (29 % de l'économie de prestations en 2046). Selon
   l'hypothèse juridique, l'économie varie de 5,2 Md€ à ≈ 0.
3. **IMM-RT-07. Horizon et cycle de vie : un flux permanent jugé sur sa phase d'activité.** Pour +100 000
   entrées/an, les pensions passent de 57 M€ en 2047 à 12,4 Md€ en 2090. Les descendants ne travaillent jamais dans
   m29, alors que leur éducation est comptée dès 2031. Les soldes à 5-20 ans favorisent les hausses d'entrées et
   pénalisent les réductions ; ce ne sont pas des soldes de long terme.
4. **IMM-RT-06. Levier « stock » : départs non bornés par le stock et sans coût administratif.** Le module accepte
   2 M de départs « irréguliers » en 10 ans. Or la Cour des comptes chiffre la lutte contre l'immigration
   irrégulière à 1,8 Md€/an, pour 11 400 éloignements forcés en 2022 et une exécution des OQTF de 7-12 % [F/E].
   La perte de consommation des irréguliers est omise. Le profil « ensemble » est incohérent : 0,62 emploi par
   personne, enfants compris ; aucune économie d'éducation. Biais favorable aux départs « irréguliers »,
   défavorable aux départs « ensemble ».
5. **IMM-RT-14. Asile : le levier « humanitaire » suppose que la réduction passe par moins de demandes.**
   - Si elle passe par plus de rejets, la population ne baisse presque pas : les déboutés deviennent irréguliers.
     Le signe des effets sur l'emploi et le solde peut s'inverser.
   - Le coût d'accueil est porté par les seules personnes protégées, au lieu de tous les demandeurs (facteur ≈ 2,5).

Suivent :
- RT-16 : recettes des nouveaux emplois aux taux apparents moyens. Allègements et progressivité sont ignorés,
  d'où ≈ 1-2 Md€ de recettes surestimées en 2047 pour +100 000/an ;
- RT-03 : chômage structurel de composition appliqué seulement aux hausses (erreur démontrée) ;
- RT-04 : composition transmise comme une PGF, amplifiée par 1/(1−α) à long terme ;
- RT-01 et RT-02 : unités du solde visé ; délai non borné ;
- RT-08 : profil de santé non normalisé (+18 %) ;
- RT-13 : ARE moyenne versée aux primo-arrivants ;
- RT-15 : intégration plus lente que dans ELIPA 2.

**Verdict.** La structure (cohortes d'écart, leviers distincts, impôts laissés à M8) est saine.
- Résultats inutilisables en l'état : les scénarios S1 et « paquet RN » (NaN) et le scénario C1 (part protégée).
- Résultats biaisés dans un sens connu : les autres scénarios.
  - Hausses d'entrées : coût surestimé à court terme (ARE, santé, intégration lente) mais recettes surestimées
    (taux moyens). Surtout, l'horizon tronque les pensions.
  - Réductions : emplois perdus surestimés (RT-03) et économies futures hors horizon.

Aucun de ces biais ne se compense de façon démontrable.

---

## Récapitulatif

| Id | Objet | Classe | Gravité | Sens de l'effet | Ordre de grandeur | Test |
|---|---|---|---|---|---|---|
| RT-01 | unités de `solde_total` | erreur démontrée | modérée | dépend de la fonction appelée | −1,5 M au lieu de 0 avec l'unité documentée | rt01 ✔ |
| RT-02 | délai non borné ; UE dans le champ | erreur démontrée | modérée | économie surestimée | délai 40 ans : 10,4 contre 5,2 Md€ ; UE 0,9 Md€ | rt02 ✔ |
| RT-03 | u* non abaissé quand des actifs sont retirés | erreur démontrée | modérée | réductions pénalisées | ≈ 7 % d'emplois retirés en trop | rt03 ✔ (factice) |
| RT-04 | composition traitée comme une PGF | simplification majeure | modérée | hausses pénalisées, réductions favorisées | −0,15 pt de PIB en 2047 (+100 k/an) | rt04 ✔ ; M8 requis |
| RT-05 | NaN de l'AME | erreur démontrée | **majeure** | résultat invalide | S1, paquet RN | rt05 ✔ |
| RT-06 | levier stock | simplification majeure / omission | **majeure** | départs « irréguliers » favorisés | coût d'éloignement 0,2-4,5 Md€/an pour 50 000 départs | rt06 ✔ |
| RT-07 | horizon, descendants, pensions | limite d'interprétation | **majeure** | hausses favorisées, réductions pénalisées | pensions ×200 de 2047 à 2090 | rt07 ✔ |
| RT-08 | profil de santé | erreur démontrée | modérée | coût surestimé | +18 % (≈ 0,8 Md€ en 2047) | rt08 ✔ |
| RT-09 | combinaisons de leviers | erreur démontrée | modérée | économie surestimée | 2,1 Md€ en 2046 (paquet) | rt09 ✔ |
| RT-10 | levier intégration | écart doc/code démontré | modérée | indéterminé | 26 k contre 104 k actifs | rt10 ✔ (factice) |
| RT-11 | part protégée, statique | hypothèse discutable | **majeure** | économie surestimée | 5,2 → ≈ 0 Md€ à droit constant | rt02(d) ✔ |
| RT-12 | minima : double condition | erreur démontrée | mineure | coût sous-estimé | ×1,4 à 3 sur 0,37 Md€ | rt02(c) ✔ |
| RT-13 | ARE des primo-arrivants (M8) | simplification | modérée | coût des entrées surestimé | 0,7-1,9 Md€ attribués, dont 30-50 % indus | rt08(c) ✔ |
| RT-14 | asile, levier humanitaire | hypothèse discutable | **majeure** | indéterminé, peut s'inverser | coût d'accueil ×2,5 | rt08(d) ✔ |
| RT-15 | τ en coupe contre panel | hypothèse discutable | modérée | coût des entrées surestimé | −14 à −18 pts contre ELIPA | rt08(a) ✔ |
| RT-16 | taux apparents moyens | simplification | modérée | recettes surestimées | 1-2 Md€ en 2047 (+100 k/an) | microsimulation à faire |
| RT-17 | mécanismes absents | omission | modérée | variable | voir détail | données à collecter |
| RT-18 | sous-motifs familiaux | hypothèse discutable | modérée | levier surestimé | voir détail | données à collecter |

✔ = exécuté ; sorties dans `labo/fiches/IMM/redteam/resultats.txt`. Ordres de grandeur pour un choc de +100 000
entrées/an réparties comme en 2024, sauf mention contraire.

---

## 1. Transmission à M8 : doubles comptes et omissions

### 1.1 Impôts et cotisations : pas de double compte (robuste après tentative)
**Tentative.** On a cherché tout calcul d'impôt, de cotisation ou de TVA dans m29 : il n'y en a aucun. Les recettes
viennent de M8 :
- `_rdb` : d61 ∝ masse salariale, d5 ∝ assiette ;
- compte APU : `ab.d61rec × masse`, TVA ∝ consommation.

La masse salariale inclut l'emploi supplémentaire produit par M8 via `population_active`, u* et la fermeture.
**Faiblesse résiduelle (RT-16).** Les taux sont *apparents moyens*. Les nouveaux emplois, d'efficacité 0,7 à 0,9,
sont concentrés près du SMIC, où les allègements généraux annulent presque les cotisations patronales et où l'IR est
faible. Pour +100 000 entrées/an, la masse salariale des nouveaux emplois atteint ≈ 30 Md€ en 2047. Un écart de 3 à
7 points de taux effectif représente 1 à 2 Md€ de recettes surestimées [H], soit 8 à 17 % des dépenses directes m29.

### 1.2 Consommation des nouveaux ménages : représentée par le revenu (robuste après tentative)
**Tentative.** Les ménages supplémentaires consomment-ils dans M8 ? M8 relie la consommation au RDB. Celui-ci inclut :
- la masse salariale (w × emploi total, donc les nouveaux emplois) ;
- les prestations m29, versées par `ajust_prestations` dans d62 ;
- l'ARE.

La consommation est donc bien représentée *par le revenu*. Il n'y a pas de besoin de consommation par tête, ce qui
est cohérent avec l'équation estimée.
**Omissions.**
- Transferts de fonds : le paramètre de 5 % est défini mais jamais utilisé, d'où une demande intérieure surestimée
  d'environ 0,8 Md€ en 2047 (RT-17).
- Irréguliers : leur consommation, financée par des revenus non déclarés, n'est pas dans le RDB. Les départs ne
  retirent donc aucune demande (RT-06).

### 1.3 Dépenses « à politique inchangée » de la référence : pas de double compte (robuste après tentative)
**Contre-hypothèse.** Sous la convention « part constante du PIB potentiel », la consommation publique et les
prestations suivraient la population active modifiée par m29, ce qui doublerait les dépenses ajoutées par m29.
**Test (lecture du code).** La croissance conventionnelle est calculée *une fois* par
`m8_reference.croissance_potentielle_conventionnelle`. Ce calcul utilise `R.ActiviteSeniors().population_active(t)`
(population Insee centrale), pas `ex.population_active`. Il est figé dans `ex.conso_publique` et
`ex.prestations_volume` avant que le programme ne modifie les exogènes. Le régime principal « R2 figé » applique un
effort imposé (`effort_impose`), lui aussi indépendant du potentiel simulé.
**Conclusion.** Pas de double compte. En variante « R2 active », la règle lit le potentiel simulé, qui inclut m29 :
c'est voulu.
**Limite à garder en tête.** La référence ne suit pas la population totale ni sa structure par âge (IMM-03). La
dépense m29 « par usager » s'ajoute donc à une référence calée sur l'activité. C'est cohérent pour un écart, pas pour
interpréter un niveau.

### 1.4 Allocations chômage : pas de double compte, mais montant moyen versé à des chômeurs sans droits (RT-13)
m29 ne calcule pas l'ARE. M8 (`_are`) verse à chaque chômeur supplémentaire la dépense moyenne de 2022, soit
≈ 17 000 € par chômeur BIT. Les chômeurs ajoutés par m29 (u = 20 % à l'arrivée, puis 11 %) reçoivent donc l'ARE
moyenne, alors que les primo-arrivants sans affiliation préalable n'ont pas de droits. Pour +100 000/an, cette ARE
implicite vaut 0,73 Md€ en 2035 et 1,9 Md€ en 2047, soit 2 à 8 fois les minima comptés par m29. Le coût des entrées
est surestimé à court terme.

### 1.5 Dépenses : conventions de comptabilité nationale (robuste)
Répartition entre les deux canaux :
- consommation publique : éducation, santé, AME, hébergement des demandeurs d'asile ;
- prestations : familles, logement, minima, pensions, ADA.

Cette répartition est conforme au SEC (la santé remboursée fait partie de P3 S13).
**Indexation.** Les montants de 2024 sont indexés sur le PIB nominal par habitant de la référence, puis déflatés par
le déflateur du PIB pour la consommation en volume. L'arithmétique a été vérifiée sur exogènes factices : l'ajout à
l'indice vaut `cp_B × vol_B / g_part`.

---

## 2. Effets de composition (chômage structurel, productivité)

### 2.1 Chômage structurel (RT-03, erreur démontrée)
La moyenne pondérée `cs = (u_ref·PA + u_nouv·da)/(PA + da)` est correcte, mais `u_nouv` n'est calculé que si da > 0.
Quand des actifs à chômage élevé sont retirés (da < 0), m29 leur attribue `u_ref` : u* ne baisse pas, alors qu'il
monte quand on en ajoute.
- Test : `rt03` (famille ±20 000/an), Δu* = +0,037 pt contre 0,000 en 2047.
- Conséquence : les emplois retirés dans M8 sont surestimés de ≈ 7 % des actifs retirés (165 000 contre 153 000).

### 2.2 Productivité (RT-04)
**Équation d'emploi.** M8 utilise `productivite` comme une productivité par tête : `dn −= productivite`, et
`cum_prod` entre dans la cible de correction d'erreur. Un effet de composition négatif *augmente* les têtes requises
par unité produite.
- **Il n'y a donc pas de risque de faire baisser la demande de travail par tête** : le signe est correct, et la
  logique des unités d'efficience est respectée.
- Pour un départ de travailleurs peu efficaces, la baisse de la demande par unité produite est elle aussi cohérente :
  il faut moins de têtes natives pour remplacer leur production.

**PIB potentiel.** M8 ajoute `cum_prod` au log du potentiel comme une PGF neutre au sens de Hicks. Avec K/Y constant
à long terme, log(Y/N) varie alors de `cum_prod/(1−α)`. Cela vaut en Cobb-Douglas comme en CES normalisée au point de
base (dérivée en π0 = α = 0,35), alors que l'effet de composition correct vaut log ē. L'effet est amplifié de 54 %
une fois le capital ajusté : −0,15 pt de PIB en 2047 pour +100 000/an.

**Effet de sens contraire.** La part s est calculée sur l'emploi total, alors que M8 applique le terme aux seules
branches marchandes, où vont les nouveaux emplois : la demande de travail marchande est sous-corrigée de ≈ 27 %.

**Interprétation.** La composition fait baisser le salaire moyen de M8 (`dlprod`). Les sorties « salaire » et les
déciles de M14 la liront comme une baisse du salaire de tous, natifs compris. Il faut l'indiquer dans la restitution.

**Test M8 (Confrontation).** Choc `productivite = x` permanent : mesurer Δlog(PIB/emploi) à 20 ans, puis comparer à
x et à x/(1−α).

---

## 3. Asymétries entre leviers et cohérence des profils

- **Réduction des entrées contre départs du stock** (RT-06, `rt06`). À nombre égal de personnes en moins (≈ 92 000
  en 2038), les deux leviers ne retirent pas la même chose :

  | Par personne en moins | Réduction des entrées | Départs « ensemble » |
  |---|---|---|
  | Emplois déclarés perdus | 0,41 | 0,62 |
  | Éducation économisée | 2 260 € | 0 € |

  Le taux d'emploi « ensemble » (62 %, 15-64 ans) est appliqué à toutes les personnes, alors que le profil compte
  0,25 enfant par personne. La santé est comptée au coefficient des 18-40 ans. Il n'y a ni naissances évitées ni
  descendants.
- **Profil « irréguliers ».**
  - Emploi de 50 %, dont 40 % déclaré [H].
  - L'efficacité moyenne est pondérée par tous les emplois, mais `emplois` ne retient que les emplois déclarés :
    pondération incohérente dans les scénarios mixtes.
  - La production du travail dissimulé, en partie dans le PIB des comptes nationaux, n'est pas retirée.
  - Les enfants scolarisés et leurs soins ne sont pas comptés.
- **Mortalité et retours** sont ignorés dans `_ajouter_departs` (négligeable à 20 ans). L'**absence de borne par le
  stock** n'est pas négligeable : rien n'empêche 2 M de départs.
- **AME.** Elle n'apparaît pas dans les flux d'entrées, ce qui est cohérent avec des entrées régulières. Mais les
  déboutés du droit d'asile qui restent ne sont représentés nulle part (RT-14).
- **Minima** (RT-12). La condition de 5 ans est appliquée deux fois. Les ressortissants de l'UE inactifs y ont accès
  dès l'arrivée, contrairement à l'arrêt Dano.
- **Prestations familiales** versées à tous les enfants arrivés, même entrés hors regroupement (RT-18).

---

## 4. Paramètres [H] contre ordres de grandeur publiés

| Paramètre | Valeur m29 | Référence | Jugement |
|---|---|---|---|
| Emploi par motif et durée | calé sur la coupe RP 2022 (écart moyen 1,5 pt) | ELIPA 2 : 54 % à 1 an, 68 % à 4 ans [F] ; m29 : 40 % et 50 % (mélange ELIPA) | défendable en niveau de long terme ; **dynamique trop lente** contre le seul panel (RT-15) ; τ ∈ [5 ; 10] trop étroit, élargir à [4 ; 10] |
| `HASARD_DEPART` | rétention à 10 ans : travail 0,66 ; famille 0,88 ; études 0,40 ; humanitaire 0,91 ; UE 0,54 | OCDE (retours) : 20-50 % de départs à 5 ans pour travail et études [E] ; sorties Insee estimées par solde [F] | plausible ; non identifié par motif ; pas de retours à la retraite (pèse sur la santé des âgés après 2047) |
| `ICF_IMMIGREES` 2,3 | appliqué à toutes les immigrées, tous motifs et durées | Insee ≈ 2,3 [F] | acceptable ; surestime pour les étudiantes ; fécondité des descendantes absente (hors horizon) |
| `COUT_ELEVE` 8 700 € | coût moyen | DEPP ≈ 9 000-9 500 € tous financeurs [E] | acceptable en moyenne ; le **coût marginal** est probablement plus bas dans un contexte de baisse des effectifs scolaires, plus haut dans les zones de concentration [H] |
| `SANTE_MOYENNE` 3 600 € × profil | moyenne du profil 1,18 | ONDAM/habitant, IJ comprises | **erreur de normalisation +18 %** (RT-08) ; retrancher les IJ |
| `AME_PAR_BENEFICIAIRE` 2 650 € ; report 35 % | 1,2 Md€ / 460 000 [F] | — | coût correct ; report [H] sans fourchette : proposer 20-60 % |
| `ASILE_PAR_ARRIVANT` 14 000 € × 1,3 an | porté par les seuls protégés | ≈ 2 Md€ / 145 000 demandeurs [E] | coût unitaire plausible ; **base erronée** (protégés au lieu de demandeurs, RT-14) |
| `PART_HORS_UE` 11 % ± 3 | uniforme pour familles, logement, minima | Cnaf : 11 % des foyers allocataires étrangers (UE comprise) [F] ; pas de ventilation des montants | ordre de grandeur plausible en moyenne, **non uniforme** : probablement plus élevé pour minima et logement, plus bas pour la PAJE [H] ; à mesurer par M4/OpenFisca |
| `PART_PROTEGEE` 35 % | — | droit constitutionnel, de l'UE et conventionnel (RT-11) | **non défendable comme valeur centrale à droit constant** ; à remplacer par des scénarios juridiques explicites |
| `PART_RECENTS_5ANS` 25 % ; règle linéaire | — | — | [H] non sourcé ; règle linéaire non bornée (RT-02) |
| `EFFICACITE` 0,65-1,05 | — | écart de salaire des immigrés de 15-25 % [E] | acceptable ; distribution autour du SMIC ignorée (RT-16) |
| `MINIMA_PAR_ADULTE` 380 € | 520 × 0,73 | — | double application de la condition de 5 ans ; surreprésentation ignorée (RT-12) |
| `LOGEMENT_PAR_PERSONNE` 520 € | ×2,2 | — | [H] non sourcé, à confronter au RP 2022 (HLM, STOCD) et aux données Cnaf |
| `PENSION_COMPLETE` × durée de séjour/43 × ē | — | — | prorata par la durée de séjour au lieu de la durée d'emploi (RT-07) ; quasi sans effet avant 2047 |

---

## 5. Mécanismes absents qui peuvent changer le signe ou l'ordre de grandeur

| Mécanisme | Effet probable si on l'ajoute | Entrée |
|---|---|---|
| Cycle de vie au-delà de 2047 (pensions, dépendance, emploi des descendants) | change l'ordre de grandeur des soldes de long terme ; sens selon l'âge et la qualification | RT-07 |
| Réactions des flux aux conditions (aimant social) | réduit l'économie *statique* et ajoute une baisse des entrées ; Danemark : −5 000/an pour −50 % de prestations (élasticité 1,3) [E] | RT-11 |
| Réactions de l'emploi et de la pauvreté à la restriction des prestations | plus d'emploi à court terme, effets défavorables sur les enfants (littérature danoise, à documenter) | RT-11 |
| Mécanisme de la politique d'asile (rejets ou baisse des demandes) | peut inverser le signe des effets d'emploi et de solde | RT-14 |
| Coût administratif et faisabilité des éloignements | réduit fortement l'économie nette des départs | RT-06 |
| Effets de réseau et regroupement en chaîne | amplifie les variations des entrées de travail et humanitaires | RT-17 |
| Logement (loyers, logement social, investissement lié à la population) | demande positive à court terme, loyers en hausse ; signe ambigu | RT-17 |
| Mineurs non accompagnés (ASE départementale) | coût par personne très supérieur aux profils ; total de l'ordre du milliard d'euros par an [H, à sourcer] | RT-17 |
| Salaires et emploi des natifs peu qualifiés | faible en agrégat, important en distribution (Edo 2015 ; Borjas-Edo 2021 ; Ortega-Verdugo) | RT-17 |
| Transferts de fonds | baisse de la demande intérieure (paramètre défini, non utilisé) | RT-17 |
| Agglomération, innovation, entrepreneuriat, fiscalité locale | signe incertain ; probablement de second ordre pour une immigration surtout peu qualifiée [O] | RT-17 |

---

## 6. Leviers de politique : la distinction est-elle respectée ?

- **Entrées.** Respecté dans le code, mais :
  - le motif « famille » n'est pas découpé en sous-motifs juridiquement atteignables (RT-18) ;
  - le levier « humanitaire » ne précise pas son mécanisme (RT-14).
- **Stock.** Distinct dans le code, mais les profils ne sont pas symétriques avec les entrées et rien ne le borne
  (RT-06).
- **Composition.** Correct : c'est un cas particulier des entrées, et la linéarité du module est vérifiée par le test
  existant. Cas limite :
  - si les actifs s'annulent (da ≈ 0) alors que l'emploi change, l'arithmétique de u* reste finie ;
  - mais pour da < 0, le taux de la référence est utilisé (RT-03).
- **Conditions.**
  - « Priorité nationale » statique, sans contrainte juridique réaliste ni réaction des comportements (RT-11) ;
  - non articulée avec les cohortes : double compte avec les entrées (RT-09) ;
  - son champ ne croît pas avec les entrants de la référence ;
  - AME : double compte possible avec les départs (RT-09) ;
  - intégration : effet temporaire par cohorte, contrairement à la documentation (RT-10) ;
  - droit au travail des demandeurs d'asile : ajout constant d'actifs sans composition ni chômage spécifique.
- **Variante démographique.** L'unité du solde visé est incohérente entre fonctions (RT-01). Le double comptage
  des sorties est corrigé dans la copie de travail.

---

## 7. Non quantifiable avec les données disponibles (`REGLES.md` §6)

| Mécanisme | Raison | Traitement proposé |
|---|---|---|
| Part des prestations versées aux étrangers hors UE, par prestation | pas de ventilation publique des montants par nationalité | M4/OpenFisca sur le RP 2022 (nationalité) ; fourchette par prestation |
| Effet de la jurisprudence sur une « priorité nationale » | dépend de révisions constitutionnelles et de négociations européennes hors du modèle | scénarios juridiques explicites (droit constant / révision constitutionnelle / dérogation UE et CEDH) |
| Stock et emploi des personnes en séjour irrégulier | pas de mesure directe | borne par l'AME et le taux de recours ; variante |
| Élasticité des flux aux conditions d'accueil en France | pas d'expérience naturelle française ; étude danoise transposable seulement comme borne | variante (élasticité 0 / 0,5 / 1,3) |
| Persistance des effets des politiques d'intégration | un seul essai de qualité (Lochmann et al.) | variante (temporaire / durable) |

---

## 8. Reproduction

```
labo/fiches/IMM/redteam/run_all.sh        # ≈ 50 s, m29 seul ; écrit resultats.txt (avec l'empreinte de m29)
```
Scripts : `rt01` à `rt10`, plus `commun.py` (cache, exogènes factices). Les tests marqués « M8 requis » (RT-04, effets
bouclés de RT-03, RT-13, RT-16) sont à exécuter par la Confrontation une fois la calibration terminée.

Hors cible, constaté en passant : `labo/registre_lacunes.yaml` ne se charge pas en YAML strict. L'entrée MAC-01
contient « doc 30 : publier » dans un scalaire non cité (ligne 96). Les entrées IMM-RT-* ajoutées ont été validées
séparément.
