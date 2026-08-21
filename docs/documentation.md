# Documentation technique — Awalé, moteur de jeu et IA de recherche adversariale

Projet de fin de module — Master Intelligence Artificielle
Version du projet : 0.1.0

---

## 1. Contexte et besoin

L'Awalé est un jeu de stratégie africain à deux joueurs, à information parfaite (aucun hasard, aucune information cachée) mais à espace de recherche combinatoirement explosif : à chaque position, un joueur dispose de 1 à 6 coups possibles, et une partie peut durer plusieurs dizaines de coups, ce qui rend l'exploration exhaustive de l'arbre de jeu impraticable au-delà de quelques coups d'avance.

Le besoin auquel répond ce projet est double :

1. **Un moteur de jeu correct et testé.** Les règles de l'Awalé — en particulier le semis avec saut de case pleine, les captures en chaîne, la règle de famine et la variante du grand chelem — sont plus subtiles qu'il n'y paraît et sources fréquentes d'erreurs d'implémentation. Le projet fournit un moteur dont chaque règle est isolée, documentée et couverte par un test dédié.
2. **Une intelligence artificielle capable de jouer à un niveau raisonnable** malgré l'explosion combinatoire, construite exclusivement à partir d'algorithmes de recherche adversariale classiques (négamax, élagage alpha-bêta, table de transposition, approfondissement itératif) et d'une fonction d'évaluation heuristique — sans aucune IA générative ni modèle appris à l'exécution.

Ce document complète le [README](../README.md) (installation, exemples, tests) en développant le contexte, les choix techniques et leurs alternatives écartées, ainsi que les métriques de réussite de l'IA.

## 2. Fonctionnalités détaillées

| Fonctionnalité | Description |
|---|---|
| `awale play` | Partie interactive humain contre IA (4 niveaux de difficulté), plateau affiché à chaque coup, statistiques de réflexion de l'IA (profondeur atteinte, nœuds explorés, temps). |
| `awale watch` | Deux IA s'affrontent automatiquement (random, greedy ou minimax), avec pause configurable entre les coups. |
| `awale bench` | Tournoi automatisé (100 parties par duel par défaut) produisant les mesures de performance de la section 4 : matrice de victoires, efficacité de l'élagage, temps de réflexion, taux de succès de la table de transposition, force en fonction de la profondeur. Exporte des CSV bruts et des graphiques matplotlib. |
| Sauvegarde / reprise | Partie sérialisée en JSON, reprise avec conservation de la limite de coups restante. |
| Configuration centralisée | `config.yaml` (difficultés, limite de coups, logging) et `data/ponderations_evaluation.yaml` (poids de l'évaluation), modifiables sans toucher au code. |
| Journalisation | Chaque coup joué et chaque fin de partie sont journalisés dans `logs/awale.log`, niveau configurable. |

## 3. Choix techniques

### 3.1 Librairies utilisées

Le projet minimise volontairement ses dépendances (aucune dépendance système, aucun compilateur requis) :

- **`rich`** — rendu du plateau et des statistiques de l'IA dans le terminal. Alternative écartée : `curses` (bien plus bas niveau pour un gain visuel marginal ici) ou une bibliothèque de TUI complète comme `textual` (surdimensionnée pour une CLI linéaire par prompts, pas un plein écran interactif).
- **`pyyaml`** — chargement de `config.yaml` et des pondérations d'évaluation. Alternative écartée : JSON (moins lisible et non commentable pour un fichier de configuration édité à la main) ou TOML (format moins répandu pour ce type de configuration hiérarchique côté utilisateurs francophones du projet).
- **`matplotlib`** — génération des graphiques du benchmark. Choix quasi sans alternative sérieuse en Python pour des graphiques statiques exportés en PNG, sans dépendance JavaScript.
- **`pytest` / `pytest-cov`** — tests et couverture. Standard de facto en Python.
- **`ruff` / `mypy`** — lint et typage statique, utilisés en développement (non nécessaires à l'exécution).

`numpy`, initialement prévu, a finalement été retiré des dépendances : aucune opération du projet n'en avait réellement besoin (les plateaux ne comportent que 12 entiers, largement gérés par les types natifs de Python), et le conserver aurait été une dépendance non justifiée.

### 3.2 Architecture

```
                        ┌─────────────────────┐
                        │        ui/          │   argparse (play/watch/bench)
                        │   cli.py, renderer.py│   + affichage rich
                        └──────────┬───────────┘
                                   │ appelle
                 ┌─────────────────┼─────────────────┐
                 ▼                                    ▼
        ┌────────────────┐                  ┌──────────────────┐
        │      ai/        │   choose_move    │   persistence/    │
        │ Player (ABC)     │◄────────────────│   save_game.py    │
        │ Human/Random/    │                  └──────────────────┘
        │ Greedy/Minimax   │
        │                  │   apply_move /
        │  search.py       │   undo_move,
        │  transposition.py│   coups_legaux
        │  evaluation.py   │──────────┐
        └──────────────────┘          ▼
                              ┌─────────────────┐
                              │      core/       │   Board (immuable)
                              │ board / rules /   │   Rules (fonctions pures)
                              │ game / exceptions │   Game (historique, fin de partie)
                              └─────────────────┘

        ┌──────────────────┐
        │   benchmark/      │  utilise ai/ + core/ pour mesurer
        │ tournament.py,    │  performance et force de l'IA
        │ plots.py          │
        └──────────────────┘
```

`core/` ne dépend d'aucun autre package du projet — c'est le socle. `ai/` dépend de `core/` mais l'ignore volontairement en retour (le moteur de jeu ne sait jamais à quel type de joueur il a affaire : polymorphisme via `Player.choose_move`). `ui/` et `benchmark/` orchestrent `ai/` et `core/` sans introduire de dépendance inverse.

### 3.3 Algorithmes et alternatives écartées

| Décision retenue | Alternative écartée | Pourquoi |
|---|---|---|
| Négamax | Minimax à deux fonctions (`max_value`/`min_value`) | Une seule fonction récursive, exploitant `evaluer(p, j) == -evaluer(p, adversaire)` : moins de code dupliqué, moins de risque de bug asymétrique entre les deux branches. |
| Élagage alpha-bêta | Recherche exhaustive (négamax nu) en production | Gain mesuré de ×11 à ×20 en nœuds explorés (profondeur 4 à 6) pour un résultat strictement identique — le négamax nu n'est conservé que comme référence de test. |
| Approfondissement itératif avec limite de temps | Recherche directe à profondeur fixe | Garantit un coup jouable même si le budget de temps est dépassé en cours de recherche ; permet d'exploiter au mieux un temps de réflexion variable (facile/difficile) sans devoir deviner à l'avance la bonne profondeur fixe. |
| Table de transposition à hachage de Zobrist | Cache indexé par tuple `(pits, joueur)` | Une clé entière 64 bits est bien moins coûteuse à hacher/comparer dans un dictionnaire Python qu'un tuple de 12 entiers, à chaque nœud de recherche. |
| Tri des coups (coup de la table en premier, puis captures décroissantes) | Ordre arbitraire (ordre des indices de case) | Maximise les coupures alpha-bêta : plus tôt un bon coup est essayé, plus vite les branches suivantes sont élaguées. |
| Évaluation : 6 composantes pondérées, combinées linéairement | Évaluation apprise (ex. régression sur des parties de référence) | Reste interprétable et modifiable sans réentraînement ; le poids de chaque composante est directement justifiable (voir `docs/EXPLICATIONS.md`), ce qui compte pour un projet évalué sur sa rigueur autant que sur sa performance brute. |
| `Board` immuable + pile d'historique dans `Game` | `Board` mutable avec `deepcopy` pour l'exploration IA | Élimine tout risque de corruption de la partie réelle par l'IA (garantie structurelle plutôt que discipline de programmation) tout en gardant `apply_move`/`undo_move` proches du gratuit (recopie de 12 entiers). |

## 4. Métriques de réussite de l'IA

Mesures produites par `awale bench` (100 parties par duel, graine aléatoire fixée pour la reproductibilité) ; détail dans `data/results/*.csv` et `docs/assets/*.png`.

- **Force relative** : Minimax bat Glouton et Aléatoire 100 parties sur 100 ; Glouton bat Aléatoire 95 parties sur 100 — hiérarchie de force conforme à l'attendu (recherche > heuristique gloutonne > hasard).
- **Efficacité de l'élagage** : à profondeur 6, l'alpha-bêta explore 1693 nœuds contre 33 798 pour le négamax nu (×20).
- **Force en fonction de la profondeur** : Minimax(profondeur 4) bat Minimax(profondeur 2) 100/100 ; Minimax(profondeur 6) bat Minimax(profondeur 4) 100/100 — la force croît strictement avec la profondeur de recherche sur les intervalles testés.
- **Table de transposition** : 13,6 % de taux de succès en situation réelle d'approfondissement itératif (profondeur 4, 20 positions).
- **Temps de réflexion** : de 0,6 ms (profondeur 2) à 24,7 ms (profondeur 6) par coup en moyenne — largement compatible avec un usage interactif même à profondeur élevée.

## 5. Usage de l'IA générative

Ce projet a été développé avec l'assistance de Claude Code. La déclaration complète — pourquoi l'IA a été utilisée à chaque phase, exemples de prompts réels, ce qui a été compris/modifié/validé après chaque réponse, estimation du taux de code généré par IA par module — est tenue à jour phase par phase dans [`docs/USAGE_IA.md`](USAGE_IA.md). Les décisions de conception non triviales sont détaillées et justifiées pédagogiquement dans [`docs/EXPLICATIONS.md`](EXPLICATIONS.md).

## 6. Fichiers de données nécessaires

| Fichier | Rôle | Nécessaire pour |
|---|---|---|
| `config.yaml` | Configuration centralisée (niveaux de difficulté, limite de coups, logging, chemin des pondérations). | Toutes les commandes CLI (valeurs par défaut utilisées si absent). |
| `data/ponderations_evaluation.yaml` | Poids des 6 composantes de la fonction d'évaluation. | `MinimaxPlayer` (valeurs par défaut du code utilisées si absent). |
| `data/results/*.csv` | Résultats bruts du dernier tournoi de benchmark. | Régénérés par `awale bench` ; déjà présents dans le dépôt pour consultation immédiate. |
| Fichier de sauvegarde JSON (créé par `--save`) | État d'une partie interrompue. | Uniquement pour `awale play --load`. |

Aucun fichier de données volumineux n'est requis : le projet ne dépend d'aucun jeu de données externe, l'IA étant purement algorithmique.
