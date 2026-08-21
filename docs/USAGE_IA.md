# Déclaration d'usage de l'IA générative

Ce document liste, phase par phase, l'usage fait de l'IA générative (Claude Code) dans ce projet. Il est tenu à jour à chaque phase, pas seulement en fin de projet, conformément à l'exigence de transparence de l'énoncé.

## Phase 0 — Initialisation du projet

**Pourquoi l'IA a été utilisée :** génération de l'arborescence standard du projet (packaging Python `src/`, séparation `core/ai/ui/benchmark/persistence`), rédaction du `.gitignore` et du `pyproject.toml`.

**Prompt réel envoyé (résumé) :** cahier des charges complet du projet (règles de l'Awalé, contraintes pédagogiques, grille de notation, découpage en 8 phases avec un commit par phase), avec consigne explicite de proposer d'abord un plan d'exécution horodaté puis de n'implémenter que la phase 0.

**Ce qui a été modifié/validé après la réponse :** arborescence acceptée telle que proposée dans le cahier des charges (aucune modification de structure à ce stade) ; contenu du `pyproject.toml` (dépendances, entry point `awale`) et du `.gitignore` à relire.

**Estimation du taux de code généré par IA pour cette phase :** ~100 % (fichiers de configuration et stubs de modules, aucune logique métier encore écrite).

## Phase 1 — Moteur de jeu (Board, Rules, Game)

**Pourquoi l'IA a été utilisée :** conception et implémentation complète du cœur métier (`core/board.py`, `core/rules.py`, `core/game.py`, `core/exceptions.py`) à partir des règles de l'Awalé décrites dans le cahier des charges (semis, saut de case de départ, capture en chaîne, grand chelem, famine, fin de partie par seuil/limite de coups/répétition), ainsi que des tests unitaires associés.

**Prompt réel envoyé (résumé) :** poursuite du prompt initial (phase 0 validée) avec la consigne « go, phase 1 » et une demande explicite de ne plus proposer de commit automatique en fin de phase (l'utilisateur commite lui-même).

**Décisions de conception prises par l'IA et à faire valider :**
- `Board` immuable (dataclass gelée) ; `Game` mutable avec une pile d'historique de plateaux pour offrir `apply_move`/`undo_move` en O(1) sans recopie ni recalcul — pensé pour la recherche arborescente de la phase 3.
- La règle de famine et le grand chelem sont vérifiés par comparaison de sommes de graines plutôt que par des cas particuliers codés en dur, pour rester corrects sur toutes les configurations de plateau.
- La détection de position répétée utilise un compteur de signatures (plateau, joueur au trait) avec seuil à 3 occurrences (répétition « threefold », par analogie aux échecs) : ce choix n'est pas explicitement quantifié dans l'énoncé et mérite validation.
- Noms des méthodes `apply_move`/`undo_move` conservés en anglais (littéralement demandés par l'énoncé), le reste de l'API du cœur de jeu est en français.

**Ce qui a été modifié/validé après la réponse :** à valider par l'utilisateur (relecture demandée avant la phase 2). Tous les scénarios de test explicitement exigés par l'énoncé ont été écrits et vérifiés : semis simple, semis avec tour complet, saut de case de départ, capture simple, capture en chaîne, capture interdite en camp propre, famine, grand chelem, victoire/égalité. Un test de coupure par répétition de position a été ajouté et vérifié empiriquement (exécution d'un scénario de graines qui tournent indéfiniment) avant d'être figé en test formel.

**Résultat des tests :** 35 tests, 100 % de couverture sur `src/awale/core/`.

**Estimation du taux de code généré par IA pour cette phase :** ~100 % du code de `core/` et de `tests/core/` (aucune ligne écrite manuellement par l'utilisateur à ce stade) ; la relecture et la validation des choix de conception restent à faire par l'utilisateur.

## Phase 2 — Hiérarchie de joueurs

**Pourquoi l'IA a été utilisée :** conception et implémentation de la classe abstraite `Player` (`ai/base.py`) et de ses sous-classes `HumanPlayer`, `RandomPlayer`, `GreedyPlayer` (`ai/human_player.py`, `ai/random_player.py`, `ai/greedy_player.py`), plus les tests associés.

**Prompt réel envoyé :** « go » (poursuite directe du plan validé en phase 0/1, aucune nouvelle contrainte).

**Décisions de conception prises par l'IA et à faire valider :**
- `choose_move` reste la méthode abstraite littéralement demandée par l'énoncé ; la mise à jour des statistiques communes est factorisée dans une méthode protégée `_enregistrer_coup` que chaque sous-classe appelle en fin d'implémentation, pour éviter de dupliquer ce compteur.
- `HumanPlayer` placé dans `ai/` (aux côtés des autres joueurs) plutôt que dans `ui/`, bien qu'il n'apparaisse pas dans l'arborescence initiale de la phase 0 — choix fait pour garder toute la hiérarchie polymorphe `Player` groupée dans un seul package.
- `RandomPlayer` accepte un générateur `random.Random` injectable, pour la reproductibilité exigée par les benchmarks de la phase 5 (graine fixée).
- Le test de légalité systématique (« 500 positions aléatoires ») fait jouer de vraies parties aléatoires via le moteur plutôt que de tirer des plateaux artificiels, pour garantir que les positions testées respectent réellement les règles.
- Ajout de deux tests défensifs (RandomPlayer/GreedyPlayer interrogés sur une partie déjà terminée) après avoir constaté que le chemin `if not coups: raise` n'était sinon jamais exercé, `Game` mettant elle-même fin à la partie dès qu'il n'y a plus de coup légal.

**Ce qui a été modifié/validé après la réponse :** à valider par l'utilisateur (relecture demandée avant la phase 3).

**Résultat des tests :** 49 tests au total, 100 % de couverture sur `src/awale/core/` et `src/awale/ai/`.

**Estimation du taux de code généré par IA pour cette phase :** ~100 % du code de `ai/base.py`, `ai/random_player.py`, `ai/greedy_player.py`, `ai/human_player.py` et `tests/ai/`.

## Phases suivantes

À compléter au fur et à mesure (phases 3 à 8), avec pour chacune : le pourquoi de l'usage de l'IA, des extraits de prompts réels, ce qui a été compris/modifié/validé, et une estimation du taux de code généré par IA par module.
