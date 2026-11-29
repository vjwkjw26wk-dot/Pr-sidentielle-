# Laboratoire — organisation de l'amélioration continue du modèle

Ouvert le 29 novembre 2026 sur la base du gel v1.0 (`8a0baf4`). Ce dossier contient tout ce qui sert à **détecter les
lacunes du modèle, proposer des évolutions, les mesurer et décider de leur intégration**. Le moteur (`src/`) n'est
modifié que par la procédure décrite ici.

## 1. Pourquoi quatre agents et pas six

Les six fonctions demandées (recherche, audit, confrontation empirique, benchmarking, red team, amélioration) sont toutes
couvertes, mais regroupées selon **ce que chaque agent produit** et non selon le thème, pour éviter que plusieurs agents
écrivent des rapports sur le même sujet sans que rien ne change dans le modèle :

| Agent | Fonctions couvertes | Produit vérifiable | Droits |
|---|---|---|---|
| **Veille** (`.claude/agents/veille.md`) | recherche scientifique, données | entrées de `sources.yaml` (fiabilité notée), paramètres candidats avec fourchette, données téléchargées et enregistrées | lecture du dépôt, web ; écrit `labo/sources.yaml`, `data/raw/` via `telechargement.py` |
| **Contradicteur** (`.claude/agents/contradicteur.md`) | audit économique + red team | fiches de lacunes (`registre_lacunes.yaml`) avec test de falsification exécutable | lecture ; écrit `labo/registre_lacunes.yaml`, `labo/fiches/` |
| **Confrontation** (`.claude/agents/confrontation.md`) | confrontation empirique + benchmarking | `labo/confrontation/` : écarts chiffrés du modèle aux cibles externes (données observées, Mésange, COR, OCDE, EUROMOD…) | exécute le modèle ; écrit `labo/confrontation/` |
| **Ingénieur** (`.claude/agents/ingenieur.md`) | amélioration | branche expérimentale `exp/<id>` + rapport du banc d'essai | écrit `src/` **sur une branche `exp/*` seulement** |

L'**intégration** dans la référence n'est confiée à aucun de ces agents : elle relève de la session principale
(« intégrateur »), selon les critères de `REGLES.md` §4, et elle est annoncée à Jean avec le rapport du banc d'essai.

## 2. Cycle

```
Veille ─┐                     ┌─> Ingénieur : branche exp/<id> ─> banc d'essai ─┐
        ├─> registre_lacunes ─┤                                                  ├─> Intégrateur : décision
Contra- ┘   (priorisé)        └─> Confrontation : cible externe chiffrée ───────┘   (référence vN+1, rapport PDF
dicteur                                                                              si jalon majeur)
```

1. Une lacune entre au registre avec un **test de falsification** : ce qu'on observerait si elle était réelle.
2. La Confrontation ajoute, quand elle existe, une **cible externe** chiffrée (observation ou modèle de référence).
3. L'Ingénieur l'implémente sur `exp/<id>`, **désactivable** (option, défaut = comportement de la référence).
4. Le **banc d'essai** (`labo/banc/`) compare la branche à la référence sur une batterie fixe ; le rapport est versé
   dans `labo/banc/rapports/`.
5. L'Intégrateur décide : intégré / gardé en variante / rejeté, avec la raison. Le registre garde la trace.

## 3. Fonctionnement régulier

- **Tâches planifiées** : un cycle hebdomadaire (voir `labo/PLANIFICATION.md`) lance une session qui lit le registre,
  traite la lacune prioritaire non bloquée (veille → contradicteur → ingénieur → banc d'essai) et pousse une branche
  `exp/*` avec son rapport. Rien n'est intégré automatiquement.
- **Sessions de travail avec Jean** : la session principale joue l'intégrateur et lance les agents en parallèle pour
  les recherches et audits ; les modifications du moteur restent séquentielles.

## 4. Fichiers

| Fichier | Rôle |
|---|---|
| `REGLES.md` | taxonomie des informations, fiabilité des sources, protocole et critères d'intégration |
| `ETAT_DES_LIEUX.md` | audit d'entrée (29/11/2026) : modules, mécanismes représentés / simplifiés / absents |
| `registre_lacunes.yaml` | backlog priorisé ; chaque lacune a un statut et un historique |
| `sources.yaml` | bibliographie et données, avec niveau de fiabilité et ce qu'elles permettent de calibrer |
| `reference/` | version de référence figée : empreintes (code, données, environnement) et indicateurs |
| `banc/` | banc d'essai : batterie de simulations, comparaison à la référence, rapports |
| `confrontation/` | cibles externes (`cibles.yaml`) et écarts du modèle |
| `fiches/` | fiches d'étude détaillées (une par chantier) |
| `journal.md` | journal daté des décisions de l'intégrateur |
