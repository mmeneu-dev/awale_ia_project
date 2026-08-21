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

## Phase 3 — Cœur IA (négamax, alpha-bêta, transposition, évaluation)

**Pourquoi l'IA a été utilisée :** implémentation complète du moteur de recherche adversariale — `ai/evaluation.py` (fonction d'évaluation pondérée), `ai/transposition.py` (hachage de Zobrist, table de transposition), `ai/search.py` (négamax nu et négamax alpha-bêta avec tri des coups), `ai/minimax_player.py` (approfondissement itératif sous contrainte de temps) — plus tous les tests associés. C'est la partie la plus dense de la note (« la logique IA doit représenter au moins 70 % du projet »).

**Prompt réel envoyé :** « go » (poursuite directe, aucune nouvelle contrainte).

**Décisions de conception prises par l'IA et à faire valider :**
- Chaque composante de l'évaluation est écrite comme une **différence** `f(joueur) - f(adversaire)` : cela garantit *par construction* la symétrie `evaluer(p, j) == -evaluer(p, j.adversaire)` exigée par le négamax, sans avoir à la vérifier a posteriori pour chaque nouvelle composante.
- La composante « proximité du seuil de 25 graines » est volontairement **quadratique** (`(score/25)²`) plutôt que linéaire, pour distinguer son rôle de celui, linéaire, de la différence de graines capturées (poids dominant) — décision de conception non triviale, à challenger si les benchmarks (phase 5) montrent un déséquilibre.
- Aux nœuds terminaux, l'évaluation utilise `Game.scores` (qui inclut l'attribution des graines restantes en cas de famine/limite/répétition) plutôt que les scores bruts du plateau — un bug a été détecté et corrigé à ce sujet : un premier scénario de test « l'IA évite un coup perdant » construit à la main donnait un résultat contre-intuitif, qui s'est avéré être un comportement *correct* de l'IA (elle anticipait qu'un blocage par famine profitait en fait au joueur qui conservait ses graines). Le scénario de test a été remplacé par une recherche empirique sur des positions réellement atteignables, validées par un oracle de recherche profonde plutôt que par un calcul à la main.
- `apply_move`/`undo_move` de `Game` sont utilisés tels quels pendant toute la recherche (pas de copie de plateau), conformément au design de la phase 1.

**Ce qui a été modifié/validé après la réponse :** à valider par l'utilisateur (relecture demandée avant la phase 4).

**Résultat des tests :** 77 tests au total. Couverture **100 % sur `core/` et `ai/`** (seul `ui/cli.py`, stub de la phase 4, n'est pas couvert). Vérifié empiriquement : à profondeur 4 depuis la position initiale, l'élagage alpha-bêta explore 113 nœuds contre 1247 pour le négamax nu (11×), pour une valeur identique.

**Estimation du taux de code généré par IA pour cette phase :** ~100 % du code de `ai/evaluation.py`, `ai/transposition.py`, `ai/search.py`, `ai/minimax_player.py` et `tests/ai/test_evaluation.py`, `test_transposition.py`, `test_search.py`, `test_minimax_player.py`.

## Phase 4 — Interface CLI, configuration, sauvegarde, logging

**Pourquoi l'IA a été utilisée :** implémentation de la CLI (`ui/cli.py`, sous-commandes `play`/`watch`/`bench`), du rendu (`ui/renderer.py`, via `rich`), de la configuration centralisée (`config.py` + `config.yaml`), du logging (`logging_conf.py`) et de la sauvegarde/reprise JSON (`persistence/save_game.py`), plus tous les tests associés.

**Prompt réel envoyé :** « Go » (poursuite directe, aucune nouvelle contrainte).

**Décisions de conception prises par l'IA et à faire valider :**
- La sauvegarde JSON ne conserve que l'état courant (plateau, scores, joueur au trait, coups déjà joués), pas l'historique complet : après une reprise, `undo_move` ne remonte qu'aux coups joués depuis le chargement, et le compteur de répétition de position repart de zéro. Compromis assumé et documenté (voir README, section Limites) plutôt que de sérialiser tout l'historique pour un gain jugé marginal.
- La limite de coups totale est préservée après reprise en recalculant `limite_restante = limite_originale - coups_déjà_joués` plutôt qu'en rejouant l'historique.
- Ajout d'une exception dédiée `PartieSauvegardeeInvalideError` (fichier absent, JSON corrompu, ou clé manquante) pour que la CLI affiche un message clair plutôt qu'une trace Python — corrige un chemin d'erreur non couvert détecté en écrivant les tests de `charger_partie`.
- `play` et `watch` partagent la même boucle de déroulement (`_derouler_partie`) pour éviter de dupliquer l'affichage et le logging entre les deux sous-commandes.
- La commande `awale bench` existe dans l'interface (`--help` fonctionne) mais n'affiche qu'un message d'attente : son implémentation réelle est prévue en phase 5, conformément à l'énoncé.

**Ce qui a été modifié/validé après la réponse :** à valider par l'utilisateur (relecture demandée avant la phase 5). Testé manuellement de bout en bout via le point d'entrée `awale` installé (`awale watch --p1 random --p2 random`), y compris la vérification du fichier `logs/awale.log`.

**Résultat des tests :** 101 tests au total. Couverture **99 % sur l'ensemble du projet** (seule ligne non couverte : le garde `if __name__ == "__main__"` de `cli.py`, non testable sous pytest).

**Estimation du taux de code généré par IA pour cette phase :** ~100 % du code de `ui/cli.py`, `ui/renderer.py`, `config.py`, `logging_conf.py`, `persistence/save_game.py` et des tests associés (`tests/test_config.py`, `tests/test_logging_conf.py`, `tests/persistence/`, `tests/ui/`).

### Correctif post-phase 4 : test manuel du jeu par l'utilisateur

**Contexte :** avant de continuer, l'utilisateur a demandé à tester le jeu réellement. En pilotant `awale play` via une séquence de coups sur l'entrée standard pour démontrer une partie complète, l'entrée s'est épuisée avant la fin de partie, ce qui a révélé un vrai défaut : une fin de saisie (EOF, ex. Ctrl+D côté utilisateur réel) pendant la saisie humaine faisait planter la CLI avec une trace Python (`EOFError` non interceptée), au lieu d'un message propre.

**Correctif :** `main()` intercepte désormais aussi `(EOFError, KeyboardInterrupt)` et affiche « Partie interrompue. » avec un code de sortie 1, en plus du traitement déjà existant des `AwaleError`. Test de non-régression ajouté (`test_commande_play_gere_proprement_une_fin_de_saisie_inattendue`).

**Estimation du taux de code généré par IA :** 100 % (correctif + test).

## Phase 5 — Benchmarks et métriques

**Pourquoi l'IA a été utilisée :** implémentation du tournoi automatisé (`benchmark/tournament.py` : matrice de victoires, efficacité de l'élagage, temps de réflexion, taux de succès de la table de transposition, force par profondeur, export CSV) et des graphiques (`benchmark/plots.py`, matplotlib), branchement de `awale bench` (avec `--quick`), plus les tests associés.

**Prompt réel envoyé :** « Go phase 5 » (avec une question annexe sur l'opportunité d'une interface graphique, traitée séparément comme discussion, pas comme code).

**Décisions de conception prises par l'IA et à faire valider :**
- `position_aleatoire_non_terminee` (génération de positions réalistes par vraies parties aléatoires) a été déplacée du fichier de test (`tests/ai/conftest.py`) vers `benchmark/tournament.py`, réutilisable par les mesures de performance ET par les tests, pour éviter une duplication de logique.
- Le taux de succès de la table de transposition est mesuré en simulant un **véritable approfondissement itératif** (profondeurs 1 à N sur la même position, avec la même table), pas des recherches isolées à profondeur fixe : la première méthode donnait un taux de succès de 0,35 % (peu représentatif), la seconde 13,6 % (représentatif de l'usage réel par `MinimaxPlayer`). Décision prise après avoir observé et comparé les deux résultats.
- `TableTransposition` a été étendue avec des compteurs `acces_reussis`/`acces_totaux` (propriété `taux_succes`), sans casser l'API existante.
- Le tournoi complet (100 parties par duel, profondeurs jusqu'à 6) prend environ 2 minutes sur cette machine : `awale bench --quick` (paramètres réduits) est fourni pour une démonstration rapide et pour les tests automatisés, qui n'exécutent jamais la version complète (trop lente pour `pytest`).
- `.gitignore` corrigé : les CSV de `data/results/` étaient exclus par erreur en phase 0 (pensés comme données régénérables) ; l'énoncé demande explicitement de les exporter comme livrable, ils sont donc désormais commités.

**Résultats obtenus (100 parties, graine fixée) :** Minimax bat Glouton et Aléatoire 100-0 ; Glouton bat Aléatoire 95-5 ; élagage alpha-bêta : 1693 nœuds contre 33798 pour le négamax nu à profondeur 6 (×20) ; Minimax(profondeur 4) bat Minimax(profondeur 2) 100-0, Minimax(profondeur 6) bat Minimax(profondeur 4) 100-0 ; taux de succès de la table de transposition : 13,6 %.

**Ce qui a été modifié/validé après la réponse :** à valider par l'utilisateur (relecture demandée avant la phase 6).

**Résultat des tests :** 122 tests au total (dont 15 dédiés au benchmark), couverture **99 % sur l'ensemble du projet**. Les deux seules branches non couvertes sont un chemin lent volontairement exclu des tests automatisés (`awale bench` sans `--quick`) et le garde `__main__` de `cli.py`.

**Estimation du taux de code généré par IA pour cette phase :** ~100 % du code de `benchmark/tournament.py`, `benchmark/plots.py`, des ajouts à `ui/cli.py` et `ai/transposition.py`, et des tests associés (`tests/benchmark/`).

## Phase 6 — Qualité et industrialisation

**Pourquoi l'IA a été utilisée :** configuration de `ruff` et `mypy` (`pyproject.toml`), correction de tous les signalements trouvés, écriture du workflow CI (`.github/workflows/ci.yml`) et du `Makefile` (`install/test/lint/typecheck/bench/play/watch/clean`).

**Prompt réel envoyé :** l'utilisateur a d'abord demandé « CI GitHub Actions pourquoi faire ? » avant de valider — l'IA a répondu par une explication courte (obligation de l'énoncé, détection de régressions, signal de sérieux pour le jury) sans coder, puis a attendu le « ok go » explicite avant d'implémenter.

**Décisions de conception prises par l'IA et à faire valider :**
- `ruff` et `mypy` ajoutés aux dépendances `dev` de `pyproject.toml`, comme anticipé et annoncé dès la phase 0 (exception documentée à la liste de dépendances « autorisées », qui ne couvrait que le runtime).
- `mypy` configuré en mode `strict` sur `src/awale` uniquement (pas sur `tests/`, où le typage strict apporterait peu face au bruit engendré) — 3 erreurs trouvées et corrigées (paramètres `logger` non annotés dans `ui/cli.py`).
- `ruff` a trouvé 26 signalements (imports mal triés, lignes trop longues, `zip()` sans `strict=`, deux `if`/`elif` fusionnables) ; tous corrigés, dont un combiné manuellement plutôt qu'via l'auto-fix pour préserver la lisibilité (`Game._mettre_a_jour_statut`).
- Couverture minimale de 80 % imposée via `[tool.coverage.report] fail_under = 80` dans `pyproject.toml` : `pytest --cov` échoue désormais si la couverture globale repasse sous ce seuil (constaté à 99 % sur l'ensemble du projet, très au-dessus de l'exigence).
- La CI n'a pas pu être testée en conditions réelles (pas de remote GitHub configuré pour ce dépôt à ce stade) : le workflow est écrit et validé syntaxiquement, mais son exécution effective reste à vérifier après le premier `git push`.

**Ce qui a été modifié/validé après la réponse :** à valider par l'utilisateur (relecture demandée avant la phase 7), en particulier après le premier push sur GitHub pour confirmer que la CI se déclenche et passe.

**Résultat des tests :** 122 tests, couverture 99 % (seuil minimal fixé à 80 %). `ruff check` et `mypy` passent sans erreur.

**Estimation du taux de code généré par IA pour cette phase :** ~100 % (configuration, corrections de lint/typage, workflow CI, Makefile).

## Phase 7 — Documentation

**Pourquoi l'IA a été utilisée :** rédaction complète du `README.md`, de `docs/documentation.md` (converti en `docs/documentation.pdf`) et de `docs/EXPLICATIONS.md`, en s'appuyant sur les données réelles produites par les phases précédentes (résultats de benchmark, sorties de terminal réellement exécutées, nombre de tests et couverture mesurés au moment de l'écriture) plutôt que sur des valeurs inventées.

**Prompt réel envoyé :** « Go » (poursuite directe du plan validé).

**Décisions de conception prises par l'IA et à faire valider :**
- `numpy` retiré des dépendances (`pyproject.toml`) après avoir constaté, en préparant la documentation, qu'il n'était utilisé nulle part dans `src/` — corrigé avant de le documenter comme dépendance dans le README, pour ne pas y faire mention d'une dépendance fantôme.
- Le PDF a été généré via un environnement Python temporaire (`markdown` + `weasyprint`), isolé dans le répertoire de travail temporaire plutôt qu'installé dans `.venv/` du projet, pour ne pas ajouter une dépendance de *build* de documentation aux dépendances de développement du projet lui-même. Aucun outil système (type `pandoc`) n'était disponible sans mot de passe `sudo`.
- Le document `docs/documentation.md` est conservé dans le dépôt comme source du PDF (conforme à l'exigence « généré depuis Markdown »), pas seulement le PDF final.
- `docs/EXPLICATIONS.md` reprend et détaille un cas réel rencontré en phase 3 (le scénario de test « l'IA évite un coup perdant » qui s'est révélé être un comportement correct de l'IA, pas un bug) comme illustration pédagogique concrète de l'intérêt de la recherche en profondeur.

**Ce qui a été modifié/validé après la réponse :** à valider par l'utilisateur (relecture demandée avant la phase 8), en particulier la lecture visuelle du PDF (non vérifiable par l'IA elle-même, faute de rendu d'écran disponible dans cet environnement — seule l'extraction de texte a pu être vérifiée automatiquement).

**Estimation du taux de code/texte généré par IA pour cette phase :** ~100 % (README, documentation PDF, EXPLICATIONS.md, script de conversion Markdown→PDF).

## Phases suivantes

À compléter au fur et à mesure (phase 8), avec pour chacune : le pourquoi de l'usage de l'IA, des extraits de prompts réels, ce qui a été compris/modifié/validé, et une estimation du taux de code généré par IA par module.
