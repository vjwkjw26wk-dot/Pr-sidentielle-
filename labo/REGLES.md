# Règles du laboratoire

Ces règles s'imposent à tous les agents et à la session principale. Elles prolongent les conventions du projet
(niveaux de preuve des paramètres, niveaux de robustesse des résultats).

## 1. Statut de chaque information

Toute affirmation versée au registre, à une fiche ou au rapport porte l'une de ces étiquettes :

| Étiquette | Sens | Exemple |
|---|---|---|
| **[F] fait observé** | mesure publiée par un producteur statistique, avec sa date et son champ | 343 024 premiers titres de séjour en 2024 (DGEF) |
| **[E] estimation** | résultat d'une méthode statistique ou d'un modèle, publié, avec son incertitude | élasticité salariale −0,7 à −1,0 (Borjas et Edo, 2021) |
| **[H] hypothèse** | choix du modèle faute de mesure ; doit être variable dans une fourchette | part des sorties du RSA vers l'emploi |
| **[O] opinion** | position d'un auteur, d'un programme, d'un agent | « la réforme serait financée » |

Un résultat **du modèle** est une estimation conditionnelle ; il hérite de l'étiquette la plus faible de ses entrées
déterminantes (un résultat qui dépend d'abord d'un [H] est présenté comme conditionnel à cette hypothèse).

## 2. Fiabilité des sources (`sources.yaml`)

| Note | Type |
|---|---|
| **A** | statistique publique ou administrative (Insee, Eurostat, DGEF, DREES, CNAV, DGFiP) ; article à comité de lecture avec identification crédible |
| **B** | rapport institutionnel (COR, Cour des comptes, France Stratégie, OCDE, CAE, Trésor, Banque de France) ; document de travail d'équipe reconnue |
| **C** | étude d'*think tank*, document partisan chiffré, presse citant une source primaire |
| **D** | source secondaire sans référence primaire, communication politique non chiffrée |

Une source C ou D ne peut pas fonder un paramètre central ; elle peut servir de borne ou de contrôle.

## 3. Ce que ne vaut pas validation

- **L'accord entre agents IA n'est pas une validation scientifique.** Deux agents qui convergent ont pu partager le
  même biais (même corpus, même formulation). Seuls valent : une donnée observée, une estimation publiée, un test
  exécutable, une confrontation chiffrée.
- Un résultat « plus intuitif » n'est pas un argument. Aucune calibration n'est modifiée pour rapprocher un résultat
  d'une attente ; une calibration ne change que si une donnée, une estimation ou une erreur démontrée le justifie.
- Une citation de littérature n'est pas une calibration : le paramètre doit être transposable (champ, période, pays,
  définition) ; sinon il est [H] et la source sert de borne.

## 4. Protocole d'intégration

1. **Branche expérimentale** `exp/<id-lacune>` issue de la référence courante. Toute nouveauté est une **option**
   dont la valeur par défaut reproduit la référence.
2. **Banc d'essai** (`python3 labo/banc/banc.py --candidat exp/<id>`) : batterie fixe (référence, chocs standard,
   programmes, scénarios démographiques) et contrôles d'identité.
3. **Critères d'intégration** (tous requis) :
   - *non-régression* : option désactivée → écart maximal nul (à 1e-9 près) sur toute la batterie ;
   - *identités* : identité dette-solde, identité démographique, transfert exact des programmes ;
   - *tests* : suites existantes passées (`tests/`), nouveaux tests ajoutés pour le mécanisme ;
   - *apport démontré* : soit une cible externe mieux approchée (`confrontation/`), soit une lacune documentée comblée
     (mécanisme absent → représenté), soit une erreur corrigée ;
   - *pas de dégradation non expliquée* : tout indicateur de la batterie qui bouge de plus que le seuil (§5) est
     expliqué dans le rapport (mécanisme, sens, ordre de grandeur attendu).
4. **Décision** consignée dans `journal.md` : intégré (référence vN+1), variante conservée, ou rejeté, avec la raison.
5. **Jalon majeur** (nouveau module, changement de calibration, changement de conclusions) → nouvelle version du
   rapport PDF.

## 5. Seuils d'alerte du banc d'essai

| Indicateur | Seuil d'explication obligatoire |
|---|---|
| PIB de la référence (niveau 2031, 2036, 2046) | 0,2 % |
| Chômage de la référence | 0,1 point |
| Solde / dette de la référence | 0,1 / 1 point de PIB |
| Multiplicateurs standard (1, 5, 10 ans) | 0,05 |
| Effets des programmes (PIB, chômage, solde, dette à 5/10/20 ans) | 0,1 % / 0,05 pt / 0,05 pt / 0,5 pt |

## 6. Ce qui ne peut pas être quantifié

Chaque fiche comporte une section « Non quantifiable avec les données disponibles » : mécanisme, raison (donnée
absente, identification impossible, littérature contradictoire), et manière dont il est traité (variante, borne,
mention qualitative). Ces mécanismes ne sont jamais silencieusement mis à zéro.
