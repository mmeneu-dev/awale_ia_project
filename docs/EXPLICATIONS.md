# Explications techniques — pour la soutenance

Ce document explique, dans le détail, *pourquoi* chaque décision technique importante du projet a été prise — pas seulement *ce qu'elle fait* (le code et ses docstrings s'en chargent). L'objectif : pouvoir répondre à n'importe quelle question du jury sans hésiter.

## 1. Pourquoi le négamax plutôt que le minimax classique ?

Le minimax « classique » s'écrit avec deux fonctions symétriques : une qui maximise (le tour du joueur MAX) et une qui minimise (le tour du joueur MIN). Le négamax exploite une propriété simple des jeux à somme nulle et à deux joueurs : **ce qui est bon pour moi est exactement l'opposé de ce qui est bon pour mon adversaire**. Formellement :

```
valeur(position, joueur) = -valeur(position, adversaire)
```

Grâce à cette propriété, une seule fonction récursive suffit : à chaque niveau, on explore les coups du joueur au trait, on appelle récursivement la même fonction pour l'adversaire, et on **inverse le signe** du résultat avant de le comparer :

```python
def negamax(position, profondeur):
    if terminal(position) or profondeur == 0:
        return evaluer(position, joueur_au_trait(position))
    meilleure_valeur = -infini
    for coup in coups_legaux(position):
        valeur = -negamax(jouer(position, coup), profondeur - 1)
        meilleure_valeur = max(meilleure_valeur, valeur)
    return meilleure_valeur
```

**Pourquoi c'est important dans ce projet précisément :** cette propriété n'est pas automatique, il faut la *garantir*. C'est pour ça que `evaluation.py` construit chaque composante comme une différence `f(joueur) - f(adversaire)` — échanger joueur et adversaire inverse mécaniquement le signe de chaque terme, donc de la somme entière. Le test `test_evaluation_est_symetrique_sur_plusieurs_positions` vérifie cette propriété explicitement.

**L'alternative écartée :** minimax à deux fonctions (`max_value`/`min_value`). Fonctionnellement équivalent, mais deux implémentations séparées doublent le risque de bug (une coquille dans un `<` au lieu d'un `>` dans une seule des deux branches, par exemple) et duplique la logique d'élagage, de tri des coups et de gestion de la table de transposition.

## 2. Comment fonctionne concrètement l'élagage alpha-bêta sur une position d'Awalé ?

L'idée : pendant l'exploration, on garde deux bornes.

- **alpha** : la meilleure valeur que le joueur au trait est déjà *assuré* d'obtenir (le pire cas qu'il acceptera).
- **beta** : la meilleure valeur que l'adversaire, plus haut dans l'arbre, est déjà assuré d'obtenir de son côté.

Dès que `alpha >= beta`, on sait que l'adversaire, plus haut dans l'arbre, ne laissera **jamais** la partie descendre jusqu'ici (il a déjà une meilleure option ailleurs) : on peut arrêter d'explorer les coups restants à ce nœud, sans changer la valeur finale retournée à la racine. C'est une coupure, pas une approximation — c'est pour ça que `test_alpha_beta_et_minimax_nu_donnent_la_meme_valeur` peut exiger une égalité stricte entre les deux algorithmes.

**Exemple concret mesuré sur ce projet** (depuis la position de départ, profondeur 4) : le négamax nu explore **1247 nœuds**, l'alpha-bêta seulement **113** — 11 fois moins de travail pour exactement la même décision. À profondeur 6, l'écart passe à ×20 (33 798 contre 1693 nœuds, voir `docs/assets/efficacite_elagage.png`).

**Pourquoi l'ordre des coups compte autant que l'élagage lui-même :** une coupure alpha-bêta n'a lieu que si on tombe *tôt* sur un bon coup pour resserrer alpha ou beta. C'est pour ça que `search._ordonner_coups` essaie d'abord le coup déjà connu de la table de transposition (probablement bon, puisqu'il a déjà été choisi à une profondeur voisine), puis trie le reste par nombre de graines capturées décroissant (une grosse capture immédiate est un candidat naturellement fort). Sans ce tri, l'élagage serait bien moins efficace — dans le pire cas (coups explorés dans le pire ordre possible), alpha-bêta ne fait pas mieux que le négamax nu.

## 3. À quoi sert le hachage de Zobrist ?

**Le problème qu'il résout : la transposition.** Deux séquences de coups différentes peuvent mener exactement à la même position de plateau (par exemple, jouer le coup A puis B, ou B puis A, s'ils touchent des cases indépendantes). Sans mécanisme dédié, l'arbre de recherche réexplorerait cette position depuis zéro à chaque fois qu'il y retombe — un gaspillage pur, puisque le résultat a déjà été calculé.

**Le principe.** On tire, une fois pour toutes, un grand nombre aléatoire (64 bits) pour chaque combinaison possible de « case × nombre de graines dans cette case », plus un nombre par joueur au trait. Le hachage d'une position est simplement le **XOR** de tous les nombres correspondant à son contenu réel. Deux positions identiques donnent toujours le même hachage (déterministe) ; deux positions différentes donnent presque toujours des hachages différents (collision extrêmement improbable avec 64 bits).

**Pourquoi XOR et pas une autre opération :** le XOR est sa propre opération inverse (`x ^ y ^ y == x`), ce qui permettrait en théorie de mettre à jour le hachage de façon incrémentale, coup par coup, sans recalculer l'intégralité du plateau (optimisation *non* implémentée ici — le projet recalcule le hachage complet à chaque nœud, plus simple à écrire et à tester, documenté comme limite connue).

**Ce que la table de transposition stocke concrètement :** pour chaque hachage déjà rencontré, la profondeur à laquelle il a été analysé, sa valeur, le type de borne (exacte, inférieure ou supérieure — voir point 4 ci-dessous), et le meilleur coup trouvé. Mesuré sur ce projet, en situation réelle d'approfondissement itératif (comme le fait `MinimaxPlayer`) : **13,6 %** des consultations de la table trouvent une entrée utilisable.

## 4. Pourquoi trois types de bornes dans la table de transposition (exacte, inférieure, supérieure) ?

Une recherche alpha-bêta coupée avant d'avoir exploré tous les coups d'un nœud ne connaît pas la valeur *exacte* de ce nœud, seulement une **borne** :

- Si la coupure a lieu parce que la meilleure valeur trouvée dépasse déjà `beta`, cette valeur est une **borne inférieure** (le vrai résultat est *au moins* aussi bon, l'exploration s'est arrêtée avant de savoir jusqu'où).
- Si aucun coup ne dépasse `alpha` (le nœud n'améliore rien par rapport à ce que le joueur avait déjà ailleurs), la valeur retournée est une **borne supérieure**.
- Seul un nœud entièrement exploré, sans coupure, donne une valeur **exacte**.

Réutiliser une entrée de la table sans distinguer ces trois cas produirait des décisions incorrectes (on pourrait couper une recherche sur la foi d'une simple borne alors qu'il fallait la valeur exacte). C'est géré explicitement par `TypeBorne` (`ai/transposition.py`) et la logique de resserrement d'`alpha`/`beta` dans `negamax_alpha_beta`.

## 5. Pourquoi ces poids dans la fonction d'évaluation ?

L'évaluation combine six composantes, chacune une différence `joueur - adversaire` :

| Composante | Poids par défaut | Pourquoi ce poids relatif |
|---|---|---|
| Graines déjà capturées | 10,0 | Composante dominante : c'est *directement* ce qui fait gagner (seuil de 25). Toutes les autres composantes ne sont que des indices sur les captures futures. |
| Proximité du seuil de 25 (quadratique) | 3,0 | Volontairement non linéaire (`(score/25)²`) : un score qui approche 25 doit peser de plus en plus lourd, pour inciter l'IA à *concrétiser* une avance en fin de partie plutôt qu'à simplement l'accumuler sans presser. |
| Cases « grenier » (≥ 12 graines) | 2,0 | Une case à 12 graines ou plus ne peut plus jamais être vidée par une seule capture (qui retire au plus 3 graines) : c'est une réserve définitivement sûre, donc un avantage réel mais indirect. |
| Zone vulnérable (cases adverses à 1 ou 2 graines) | 1,0 | Une menace, pas une capture réalisée — d'où un poids modeste : ça ne vaut que si l'IA peut effectivement l'exploiter au coup suivant, ce que la recherche en profondeur vérifie de toute façon. |
| Graines dans son propre camp | 0,5 | Léger avantage positionnel (plus de matière à jouer, plus d'options), mais sans lien direct avec la victoire — d'où le plus petit poids parmi les composantes non nulles. |
| Mobilité (nombre de coups légaux) | 0,5 | Plus d'options aujourd'hui, c'est statistiquement plus d'options demain ; effet réel mais diffus, poids modeste. |

**Pourquoi ces valeurs précises et pas d'autres ?** Elles reflètent un ordre de grandeur raisonné (capturer une graine réelle doit compter bien plus qu'une menace ou qu'une case grenier), pas un réglage optimisé automatiquement — c'est une limite assumée du projet (voir README, section Limites). Elles sont modifiables sans toucher au code via `data/ponderations_evaluation.yaml`.

## 6. Pourquoi `Board` immuable et `Game` mutable avec historique ?

Deux besoins qui semblent contradictoires :

1. L'IA doit pouvoir explorer des dizaines de milliers de positions hypothétiques par coup **sans jamais risquer de corrompre la partie réellement en cours** (imaginez un bug qui, en explorant une variante, modifierait par erreur le plateau réel — désastreux et difficile à détecter).
2. Cette exploration doit être **rapide** : des millions d'allers-retours "jouer un coup / l'annuler" par partie complète.

La solution retenue : `Board` est une structure immuable (impossible à modifier après création — toute évolution crée un nouvel objet). `Game` gère une **pile** de ces plateaux successifs. `apply_move` empile un nouveau plateau ; `undo_move` dépile — une opération en O(1), sans recalcul, parce que chaque `Board` ne contient que 12 entiers et deux scores (copie quasi gratuite). C'est ce qui rend `apply_move`/`undo_move` assez rapides pour servir de base à toute la recherche, plutôt que de reconstruire un plateau depuis zéro à chaque nœud.

## 7. Pourquoi la règle de famine et le grand chelem sont-elles calculées par comparaison de sommes plutôt que par des cas particuliers ?

Un piège classique : coder la règle du grand chelem comme « si le coup capture toutes les cases adverses non vides », en énumérant des cas. Le projet fait plus simple et plus sûr : après avoir déterminé la chaîne de captures (en remontant depuis la dernière case tant que la case est adverse et contient 2 ou 3 graines), on compare **la somme des graines capturées** à **la somme totale des graines actuellement dans le camp adverse**. Si elles sont égales, le coup viderait tout le camp adverse : la capture est annulée. Cette formulation couvre automatiquement tous les cas (chaîne courte, longue, camp adverse presque vide...) sans qu'il faille les énumérer un par un — et donc sans risque d'en oublier un.

La règle de famine suit le même principe : on ne code pas « si le joueur a exactement une case jouable qui... », on filtre simplement les coups légaux à ceux qui, une fois *simulés*, laissent l'adversaire avec au moins une graine sur le plateau.

## 8. Un exemple réel où l'IA a surpris — et pourquoi elle avait raison

En construisant les tests de la phase 3, un premier scénario censé démontrer que « l'IA évite un coup perdant » donnait un résultat contre-intuitif : à profondeur 2, l'IA choisissait le coup qui semblait exposer une capture de 2 graines à l'adversaire, plutôt qu'une alternative apparemment sûre.

En creusant (voir `docs/USAGE_IA.md`, phase 3), ce n'était pas un bug : après le coup « risqué », l'adversaire se retrouvait sans aucune graine sur son propre camp (famine), *et sans coup possible pour se nourrir* — la partie s'arrêtait immédiatement, et la règle de famine attribuait à l'IA toutes les graines restant sur le plateau (6, contre les 2 concédées). L'IA avait anticipé une interaction entre la recherche et la règle de famine qu'un raisonnement local (juste « qui capture quoi ce tour-ci ») ne pouvait pas voir. C'est exactement ce qu'une recherche en profondeur est censée apporter par rapport à une heuristique gloutonne — et une bonne illustration, pour la soutenance, de la différence entre `GreedyPlayer` (myope) et `MinimaxPlayer` (qui anticipe).
