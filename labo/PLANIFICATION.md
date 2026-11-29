# Fonctionnement régulier du laboratoire

## Cycle hebdomadaire (tâche planifiée)

**Statut au 29/11/2026 : non activée** (création refusée par les autorisations de la session ; à créer avec l'accord de Jean). Une fois activée, une tâche planifiée lancera chaque semaine une session autonome sur le dépôt (branche `labo`). La session :

1. lit `labo/README.md`, `labo/REGLES.md`, `labo/registre_lacunes.yaml`, `labo/journal.md` ;
2. choisit **une** lacune : priorité la plus haute, statut `ouverte` ou `en_etude`, dépendances levées ;
3. joue successivement les rôles **Veille** (sources), **Contradicteur** (test de falsification), puis
   **Ingénieur** (branche `exp/<id>`, option désactivable, tests, banc d'essai) — selon `.claude/agents/*.md` ;
4. pousse la branche `exp/<id>` et met à jour, sur `labo`, le registre (statut `teste` ou `en_etude`), la fiche et
   `journal.md` (section « Cycles autonomes ») ;
5. **n'intègre rien** dans la référence ; elle signale dans le journal ce qui est prêt pour décision.

Garde-fous : une seule lacune par cycle ; durée bornée (les environnements calibrés se reconstruisent en ≈ 50 min si le
cache `outputs/` est absent) ; en cas d'échec, l'état et la cause sont écrits dans le journal plutôt que contournés.

## Sessions de travail avec Jean

La session principale joue l'intégrateur. Elle peut lancer les agents en parallèle pour la veille, la confrontation et
la red team ; elle garde seule la main sur la branche de référence.
