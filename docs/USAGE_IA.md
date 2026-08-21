# Déclaration d'usage de l'IA générative

Ce projet a été développé avec Claude Code (Anthropic) comme assistant de programmation. Ce document déclare honnêtement l'usage fait de l'IA, conformément à l'exigence de l'énoncé : **le code source est presque intégralement généré par l'IA**, phase par phase, à partir d'un cahier des charges détaillé fourni par l'étudiant et d'un travail continu de cadrage, de test et de validation de sa part.

## Rôle de l'étudiant

Le code n'a pas été tapé à la main — ce serait mentir de le prétendre. Le rôle réellement tenu tout au long du projet a été celui d'un **product owner / relecteur technique**, avec des interventions concrètes, pas seulement des approbations :

- **Cahier des charges initial** (fourni en une seule fois, avant toute ligne de code) : règles exactes de l'Awalé et variantes retenues, grille de notation détaillée, découpage en 8 phases avec convention de commit par phase, contraintes techniques (dépendances autorisées, Python 3.11+, aucune IA à l'exécution), consigne explicite de proposer un plan avant de coder. C'est le document qui a piloté l'intégralité du projet.
- **Changement du processus de commit** dès la phase 1 : demande explicite de commiter soi-même plutôt que de laisser l'IA le faire — tenu jusqu'à la fin, sauf exception ponctuelle assumée en fin de projet (volume important à traiter avant une deadline).
- **Test manuel de l'application réelle** (au clavier, pas seulement via les tests automatisés), qui a révélé un vrai bug (crash `EOFError` non intercepté sur Ctrl+D pendant une saisie humaine) — corrigé et couvert par un test de non-régression.
- **Questions de cadrage avant d'autoriser du travail supplémentaire** : par exemple « CI GitHub Actions pourquoi faire ? » posée *avant* validation de la phase 6, ou la pertinence d'une interface graphique (tranchée en faveur d'un report en bonus, pour prioriser les phases notées).
- **Corrections factuelles directes** : nom exact du master (TRIED - IA) sur plusieurs fichiers, dont certains modifiés à la main directement dans l'éditeur.
- **Relecture critique des livrables** : détection que l'historique Git conserve les anciennes versions d'un fichier même après réécriture (question posée avant de faire cette relecture, plutôt que supposé), et retour explicite que ce document sous-représentait la contribution réelle — à l'origine de la présente réécriture.

## Vue d'ensemble par phase

| Phase | Contenu généré | Décision non triviale retenue | Code IA |
|---|---|---|---|
| 0 — Init | Arborescence, `pyproject.toml`, `.gitignore` | Structure conforme au cahier des charges | ~100 % |
| 1 — Moteur de jeu | `core/` (`board`, `rules`, `game`, `exceptions`) + tests | `Board` immuable + pile d'historique dans `Game` pour un `apply_move`/`undo_move` en O(1), pensé pour la recherche de la phase 3 | ~100 % |
| 2 — Joueurs | `ai/base.py` (ABC `Player`) + `Human/Random/Greedy` + tests | `HumanPlayer` regroupé dans `ai/` avec les autres joueurs plutôt que dans `ui/`, pour garder la hiérarchie polymorphe dans un seul package | ~100 % |
| 3 — Cœur IA | `evaluation.py`, `transposition.py`, `search.py`, `minimax_player.py` + tests | Chaque composante de l'évaluation codée comme une différence `f(joueur) - f(adversaire)`, ce qui garantit la symétrie négamax par construction. Un scénario de test initial contre-intuitif a révélé un comportement *correct* de l'IA plutôt qu'un bug (voir `docs/EXPLICATIONS.md`, §8) | ~100 % |
| 4 — CLI, config, sauvegarde | `ui/cli.py`, `renderer.py`, `config.py`, `logging_conf.py`, `persistence/` + tests | Sauvegarde JSON volontairement partielle (état courant, pas l'historique complet) — compromis documenté | ~100 % |
| 5 — Benchmarks | `benchmark/tournament.py`, `plots.py` + tests | Taux de succès de la table de transposition mesuré en situation réelle d'approfondissement itératif (13,6 %) plutôt qu'en recherches isolées (0,35 %, peu représentatif) — décision prise après avoir comparé les deux | ~100 % |
| 6 — Qualité | CI GitHub Actions, Makefile, corrections ruff/mypy | Couverture minimale de 80 % imposée par la configuration (`fail_under`), constatée à 99 % | ~100 % |
| 7 — Documentation | README, `documentation.pdf`, `EXPLICATIONS.md` | PDF généré via un environnement Python jetable (`markdown` + `weasyprint`), pour ne pas ajouter de dépendance de build au projet livré | ~100 % |

Détails complets par phase (prompts, tests, chiffres exacts) disponibles dans l'historique Git de ce fichier (`git log -p -- docs/USAGE_IA.md`) — conservés par transparence plutôt que supprimés en réduisant ce document.

## Estimation globale

**Code source (`src/`, `tests/`) : ~100 % généré par l'IA**, sur la base d'un cahier des charges détaillé et d'allers-retours continus de cadrage et de validation. **122 tests, 99 % de couverture.** Aucune ligne de code métier n'a été écrite manuellement par l'étudiant ; son rôle a porté sur la spécification, la priorisation, le test manuel et le contrôle qualité des livrables — déclaré ici sans enjolivement, conformément à l'énoncé.
