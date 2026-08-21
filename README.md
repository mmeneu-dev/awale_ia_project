# Awalé — moteur de jeu et IA de recherche adversariale

Moteur de jeu d'Awalé (mancala africain) avec une intelligence artificielle bâtie sur négamax, élagage alpha-bêta, approfondissement itératif et table de transposition (hachage de Zobrist) — sans aucune API d'IA générative à l'exécution : toute l'intelligence de jeu est algorithmique.

Projet réalisé dans le cadre d'un module de Master en Intelligence Artificielle.

## Sommaire

- [Présentation](#présentation)
- [Règles de l'Awalé et variantes retenues](#règles-de-lawalé-et-variantes-retenues)
- [Fonctionnalités](#fonctionnalités)
- [Installation et lancement](#installation-et-lancement)
- [Exemples d'utilisation](#exemples-dutilisation)
- [Tests](#tests)
- [Architecture](#architecture)
- [Métriques](#métriques)
- [Limites connues et pistes d'amélioration](#limites-connues-et-pistes-damélioration)
- [Usage de l'IA générative](#usage-de-lia-générative)

## Présentation

**Le problème traité.** L'Awalé est un jeu de stratégie à information parfaite (pas de hasard, pas d'information cachée), mais son arbre de jeu est bien trop grand pour être exploré exhaustivement. Le projet répond à une double question : comment implémenter *correctement* les règles d'un jeu dont la mécanique de semis et de captures en chaîne est plus subtile qu'il n'y paraît, et comment construire une IA capable de jouer à un niveau raisonnable malgré cette explosion combinatoire ?

**Public cible.** Un jury académique évaluant la rigueur du moteur de jeu et la qualité de l'implémentation de la recherche adversariale ; plus largement, toute personne voulant étudier une implémentation pédagogique et testée de négamax/alpha-bêta appliquée à un jeu concret plutôt qu'à un exemple jouet.

**Ce que ce projet n'est pas.** Une IA de niveau compétition (l'évaluation reste une heuristique pondérée simple, pas un réseau de neurones entraîné) ni une interface graphique — l'interaction se fait en ligne de commande, volontairement, pour concentrer l'effort sur le moteur de jeu et l'IA (70 % du projet).

## Règles de l'Awalé et variantes retenues

- **Plateau** : 12 cases en 2 rangées de 6. Sud possède les cases 0 à 5, Nord les cases 6 à 11. 4 graines par case au départ (48 graines au total).
- **Semis** : on prend toutes les graines d'une case non vide et on les sème une par une dans les cases suivantes, indice croissant modulo 12 (sens antihoraire).
- **Case de départ** : si elle contenait 12 graines ou plus, elle est sautée pendant le semis et reste vide.
- **Capture** : si la dernière graine sème dans une case adverse qui contient alors 2 ou 3 graines, ces graines sont capturées ; on remonte ensuite en arrière et on capture de la même façon chaque case adverse précédente contenant 2 ou 3 graines, jusqu'à la première case qui ne remplit pas la condition ou à la sortie du camp adverse.
- **Famine** : si l'adversaire n'a plus aucune graine, le joueur est obligé de jouer un coup qui lui en apporte au moins une. Si aucun coup ne le permet, la partie s'arrête et chaque camp capture les graines restant sur son propre plateau.
- **Grand chelem** (variante retenue) : un coup qui capturerait la totalité des graines de l'adversaire est légal, mais **aucune capture n'a lieu** — les graines restent sur le plateau. Implémenté dans `Rules._appliquer_captures` (`src/awale/core/rules.py`), testé par `test_grand_chelem_est_legal_mais_ne_capture_rien`.
- **Fin de partie** : un joueur atteint 25 graines capturées et gagne ; 24 partout est une égalité. Une limite de coups configurable (200 par défaut) et une détection de position répétée (même plateau + même joueur au trait revenant 3 fois) coupent les parties cycliques ; les graines encore sur le plateau sont alors attribuées à leur camp respectif.

## Fonctionnalités

### Commandes disponibles (CLI `awale`)

| Commande | Rôle |
|---|---|
| `awale play --difficulty {easy,medium,hard,expert} [--first human\|ia] [--save FICHIER] [--load FICHIER]` | Partie humain contre IA, plateau affiché à chaque coup, coup/profondeur/nœuds/temps de l'IA indiqués. |
| `awale watch --p1 {random,greedy,minimax} --p2 {random,greedy,minimax} [--difficulty ...] [--delay SECONDES]` | Deux IA s'affrontent, avec une pause animée entre les coups. |
| `awale bench [--quick]` | Tournoi automatisé complet (100 parties par duel) ou rapide (démonstration), génère les CSV et graphiques de la section [Métriques](#métriques). |

### Autres fonctionnalités

- Sauvegarde et reprise de partie en JSON (`--save`/`--load`), avec conservation correcte de la limite de coups restante.
- Journalisation vers `logs/awale.log`, niveau configurable.
- Configuration centralisée (`config.yaml`) : niveaux de difficulté, limite de coups, pondérations de l'évaluation.
- Sortie propre (message, pas de trace Python) sur Ctrl+D/Ctrl+C pendant une saisie humaine.

### Bonus

Aucun bonus (MCTS, interface web, livre d'ouvertures) n'a été implémenté : l'effort a porté sur l'exhaustivité et la qualité des phases obligatoires plutôt que sur ces extensions. Voir [Limites connues](#limites-connues-et-pistes-damélioration).

## Installation et lancement

**Prérequis** : Python 3.11 ou plus récent, `pip`. Aucune dépendance système particulière (pas de compilateur C, pas de GPU).

```bash
git clone <url-du-dépôt>
cd awale_IA_Project
make install                 # crée .venv/ et installe le projet + outils de dev
source .venv/bin/activate
```

Sans `make` :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

**Lancer une partie :**

```bash
awale play --difficulty easy      # facile, réponses quasi instantanées
awale play --difficulty hard      # plus fort, réflexion plus longue
awale watch --p1 minimax --p2 greedy --delay 0.3
```

## Exemples d'utilisation

### `awale watch --p1 minimax --p2 greedy --difficulty medium`

Sortie réelle (tronquée), Minimax (Sud) contre Greedy (Nord) :

```
Minimax (medium) joue la case 1 (profondeur 4, 30 nœuds, 0.00s)
 [6]    [7]    [8]    [9]   [10]   [11]
  1      1      0      0      1     13
  0      0      1      1      1      2
 [0]    [1]    [2]    [3]    [4]    [5]
Score — Sud : 21   Nord : 6
Au trait : NORD
 [6]    [7]    [8]    [9]   [10]   [11]
  2      2      1      1      2      0
  0      0      2      2      2      3
 [0]    [1]    [2]    [3]    [4]    [5]
Score — Sud : 21   Nord : 10
Au trait : SUD
Minimax (medium) joue la case 5 (profondeur 4, 24 nœuds, 0.00s)
Victoire de Sud — Sud : 29, Nord : 10
```

### `awale play --difficulty easy --first human`

```
 [6]    [7]    [8]    [9]   [10]   [11]
  4      4      4      4      4      4
  4      4      4      4      4      4
 [0]    [1]    [2]    [3]    [4]    [5]
Score — Sud : 0   Nord : 0
Au trait : SUD
Vous, choisissez une case parmi [0, 1, 2, 3, 4, 5] : 0
 [6]    [7]    [8]    [9]   [10]   [11]
  4      4      4      4      4      4
  0      5      5      5      5      4
Au trait : NORD
Minimax (easy) joue la case 7 (profondeur 2, 21 nœuds, 0.00s)
```

## Tests

```bash
make test
# équivalent à :
pytest --cov=awale --cov-report=term-missing
```

- **122 tests**, **99 % de couverture globale** (seuil minimal imposé : 80 %, voir `[tool.coverage.report]` dans `pyproject.toml`).
- Couvrent : semis (simple, tour complet du plateau, saut de case de départ), captures (simple, en chaîne, interdite en camp propre), famine, grand chelem, victoire/égalité/attribution par limite ou répétition ; polymorphisme et légalité systématique des 4 types de joueurs ; équivalence négamax/alpha-bêta et gain de l'élagage ; symétrie et composantes isolées de l'évaluation ; sauvegarde/reprise JSON ; CLI de bout en bout (y compris les sorties d'erreur).
- `make lint` (`ruff`) et `make typecheck` (`mypy --strict` sur `src/awale`) complètent la validation.

## Architecture

```
src/awale/
  core/            # Cœur métier, sans aucune dépendance à l'IA ou à la CLI
    board.py       #   Board (immuable), Joueur, constantes du jeu
    rules.py       #   Semis, captures en chaîne, légalité — fonctions pures
    game.py        #   Game : historique, apply_move/undo_move, fin de partie
    exceptions.py  #   Hiérarchie d'exceptions métier (AwaleError et sous-classes)
  ai/              # Joueurs et moteur de recherche
    base.py        #   Player (ABC) : interface polymorphe choose_move
    human_player.py, random_player.py, greedy_player.py  # Joueurs de référence
    minimax_player.py  # Approfondissement itératif + limite de temps
    search.py       #   negamax (référence) et negamax_alpha_beta (+ TT, tri des coups)
    transposition.py   # Hachage de Zobrist, TableTransposition (avec taux de succès)
    evaluation.py   #   Évaluation pondérée, 6 composantes symétriques, YAML configurable
  ui/              # Interface utilisateur
    cli.py          #   argparse : play / watch / bench
    renderer.py     #   Affichage rich du plateau et des statistiques IA
  benchmark/       # Mesures de performance (phase 5)
    tournament.py   #   Tournoi, mesures d'élagage/temps/TT/force, export CSV
    plots.py        #   Graphiques matplotlib
  persistence/     # Sauvegarde/reprise
    save_game.py
  config.py        # Configuration centralisée (config.yaml)
  logging_conf.py  # Logger applicatif (logs/awale.log)
tests/             # Miroir de src/awale/, un test par comportement
data/
  ponderations_evaluation.yaml   # Poids de l'évaluation, modifiables sans coder
  results/*.csv                  # Résultats bruts du benchmark
docs/
  assets/*.png     # Graphiques du benchmark
  USAGE_IA.md, EXPLICATIONS.md, documentation.md, documentation.pdf
```

### Justification des choix techniques principaux

- **`Board` immuable + `Game` mutable avec pile d'historique** : l'immutabilité de `Board` garantit qu'une exploration de l'IA ne peut jamais corrompre la partie réelle ; la pile d'historique de `Game` rend `apply_move`/`undo_move` quasi gratuits (recopie de 12 entiers), déterminant pour une recherche qui explore des dizaines de milliers de nœuds par coup.
- **Négamax plutôt que minimax classique** : une seule fonction récursive (`-negamax(enfant)`) au lieu de deux fonctions symétriques `max`/`min`, en s'appuyant sur la propriété `evaluer(position, joueur) == -evaluer(position, adversaire)` — moins de code dupliqué, moins de risque d'introduire une asymétrie de bug entre les deux variantes.
- **Chaque composante de l'évaluation codée comme une différence** `f(joueur) - f(adversaire)` : garantit la symétrie négamax *par construction*, sans devoir la revérifier à chaque nouvelle composante.
- **Table de transposition à hachage de Zobrist** plutôt qu'un simple cache par `(pits, joueur)` : le hachage tient sur un entier 64 bits, bien moins coûteux à utiliser comme clé de dictionnaire qu'un tuple de 12 entiers à chaque nœud.
- **CLI + `rich` plutôt qu'une interface graphique** : concentre le temps de développement sur le moteur de jeu et l'IA (l'énoncé exige 70 % du projet en logique IA), tout en restant démontrable en un seul terminal.

## Métriques

Résultats du tournoi complet (`awale bench`, 100 parties par duel, graine aléatoire fixée — reproductibles avec `executer_suite_de_benchmarks()`).

**Matrice de victoires** (`data/results/matrice_victoires.csv`) :

| Duel | Victoires A | Victoires B | Égalités |
|---|---|---|---|
| Aléatoire vs Glouton | 5 | 95 | 0 |
| Aléatoire vs Minimax | 0 | 100 | 0 |
| Glouton vs Minimax | 0 | 100 | 0 |

![Matrice de victoires](docs/assets/matrice_victoires.png)

**Efficacité de l'élagage alpha-bêta** (`data/results/efficacite_elagage.csv`) — depuis la position initiale :

| Profondeur | Nœuds (négamax nu) | Nœuds (alpha-bêta) | Réduction |
|---|---|---|---|
| 2 | 43 | 18 | ×2,4 |
| 4 | 1 247 | 113 | ×11 |
| 6 | 33 798 | 1 693 | ×20 |

![Efficacité de l'élagage alpha-bêta](docs/assets/efficacite_elagage.png)

**Temps de réflexion moyen par coup** (`data/results/temps_reflexion.csv`) :

| Profondeur | Temps moyen |
|---|---|
| 2 | 0,6 ms |
| 4 | 5,0 ms |
| 6 | 24,7 ms |

**Taux de succès de la table de transposition** (approfondissement itératif, profondeur 4, 20 positions) : **13,6 %** (`data/results/taux_succes_transposition.csv`).

**Force en fonction de la profondeur** (`data/results/force_par_profondeur.csv`) :

| Confrontation | Victoires du plus profond |
|---|---|
| Profondeur 4 vs 2 | 100/100 |
| Profondeur 6 vs 4 | 100/100 |

![Force en fonction de la profondeur](docs/assets/force_par_profondeur.png)

## Limites connues et pistes d'amélioration

- **Évaluation heuristique simple** : 6 composantes pondérées à la main (`data/ponderations_evaluation.yaml`), pas apprises. Une recherche d'hyperparamètres (par exemple via les résultats du tournoi) pourrait affiner les poids.
- **Iterative deepening non préemptif** : le temps n'est vérifié qu'*entre* deux profondeurs, jamais pendant l'exploration d'une profondeur — la dernière itération peut dépasser légèrement `temps_max_secondes`. Une implémentation avec interruption coopérative à l'intérieur du négamax lèverait cette limite.
- **Sauvegarde partielle** : le JSON de sauvegarde ne conserve que l'état courant, pas l'historique complet ; après une reprise, `undo_move` ne remonte qu'aux coups joués depuis le chargement, et le compteur de répétition de position repart de zéro.
- **Hachage de Zobrist recalculé intégralement** à chaque nœud plutôt que mis à jour incrémentalement coup par coup — plus simple à écrire et à tester, mais plus lent que la technique standard pour de très grandes profondeurs.
- **Pas d'interface graphique ni de MCTS** (bonus non traités, voir énoncé) : opportunités d'extension si le temps le permet.
- **Zone vulnérable évaluée en surface** : la composante ne regarde que les cases *déjà* à 1 ou 2 graines, pas les menaces qui n'apparaîtront qu'après plusieurs coups.

## Usage de l'IA générative

Ce projet a été développé avec Claude Code comme assistant de programmation. La déclaration complète et détaillée (prompts réels, décisions prises phase par phase, taux de code généré par module) est tenue à jour dans [`docs/USAGE_IA.md`](docs/USAGE_IA.md) depuis la phase 0. Les choix de conception non triviaux et leur justification pédagogique sont développés dans [`docs/EXPLICATIONS.md`](docs/EXPLICATIONS.md).
