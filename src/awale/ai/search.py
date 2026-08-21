"""Algorithmes de recherche adversariale : négamax nu et négamax alpha-bêta.

Les deux variantes coexistent volontairement : le négamax nu sert de référence
de correction (aucun élagage, donc aucun risque de bug de coupure) et permet
de mesurer, nœud par nœud, le gain apporté par l'élagage alpha-bêta — l'un des
résultats chiffrés attendus du benchmark (phase 5).

Toute la recherche s'appuie sur `Game.apply_move`/`undo_move` plutôt que sur
des copies de plateau : la pile d'historique de `Game` rend l'aller-retour
quasi gratuit, ce qui est déterminant quand on explore des dizaines de
milliers de nœuds par coup.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from awale.ai.transposition import EntreeTable, TableTransposition, TableZobrist, TypeBorne
from awale.core.board import NUM_CASES, Board, Joueur
from awale.core.game import Game
from awale.core.rules import Coup, Rules

FonctionEvaluation = Callable[[Board, Joueur], float]


@dataclass(frozen=True, slots=True)
class ResultatRecherche:
    """Issue d'une recherche : meilleur coup trouvé, sa valeur, et le coût exploré."""

    meilleur_coup: Coup | None
    valeur: float
    noeuds_explores: int


def negamax(game: Game, profondeur: int, evaluer: FonctionEvaluation) -> ResultatRecherche:
    """Négamax sans élagage : explore la totalité de l'arbre jusqu'à `profondeur`."""
    if game.est_terminee or profondeur == 0:
        return ResultatRecherche(None, _evaluer_position(game, evaluer), 1)

    meilleur_coup: Coup | None = None
    meilleure_valeur = float("-inf")
    noeuds = 1
    for coup in game.coups_legaux():
        game.apply_move(coup)
        resultat_enfant = negamax(game, profondeur - 1, evaluer)
        game.undo_move()
        noeuds += resultat_enfant.noeuds_explores
        valeur = -resultat_enfant.valeur
        if valeur > meilleure_valeur:
            meilleure_valeur = valeur
            meilleur_coup = coup
    return ResultatRecherche(meilleur_coup, meilleure_valeur, noeuds)


def negamax_alpha_beta(
    game: Game,
    profondeur: int,
    evaluer: FonctionEvaluation,
    alpha: float = float("-inf"),
    beta: float = float("inf"),
    table: TableTransposition | None = None,
    zobrist: TableZobrist | None = None,
) -> ResultatRecherche:
    """Négamax avec élagage alpha-bêta, table de transposition et tri des coups.

    `alpha`/`beta` sont exposés en paramètres pour permettre à l'approfondissement
    itératif (`MinimaxPlayer`) de rappeler cette fonction à chaque profondeur ;
    la racine utilise la fenêtre complète par défaut.
    """
    empreinte = zobrist.hacher(game.plateau, game.joueur_courant) if zobrist is not None else None
    coup_table: Coup | None = None

    if table is not None and empreinte is not None:
        entree = table.recuperer(empreinte)
        if entree is not None:
            coup_table = entree.meilleur_coup
            if entree.profondeur >= profondeur:
                if entree.type_borne is TypeBorne.EXACTE:
                    return ResultatRecherche(entree.meilleur_coup, entree.valeur, 1)
                if entree.type_borne is TypeBorne.BORNE_INFERIEURE:
                    alpha = max(alpha, entree.valeur)
                elif entree.type_borne is TypeBorne.BORNE_SUPERIEURE:
                    beta = min(beta, entree.valeur)
                if alpha >= beta:
                    return ResultatRecherche(entree.meilleur_coup, entree.valeur, 1)

    if game.est_terminee or profondeur == 0:
        return ResultatRecherche(None, _evaluer_position(game, evaluer), 1)

    alpha_origine = alpha
    coups_ordonnes = _ordonner_coups(game, game.coups_legaux(), coup_table)
    meilleur_coup = coups_ordonnes[0]
    meilleure_valeur = float("-inf")
    noeuds = 1
    for coup in coups_ordonnes:
        game.apply_move(coup)
        resultat_enfant = negamax_alpha_beta(game, profondeur - 1, evaluer, -beta, -alpha, table, zobrist)
        game.undo_move()
        noeuds += resultat_enfant.noeuds_explores
        valeur = -resultat_enfant.valeur
        if valeur > meilleure_valeur:
            meilleure_valeur = valeur
            meilleur_coup = coup
        alpha = max(alpha, valeur)
        if alpha >= beta:
            break

    if table is not None and empreinte is not None:
        type_borne = TypeBorne.EXACTE
        if meilleure_valeur <= alpha_origine:
            type_borne = TypeBorne.BORNE_SUPERIEURE
        elif meilleure_valeur >= beta:
            type_borne = TypeBorne.BORNE_INFERIEURE
        table.enregistrer(empreinte, EntreeTable(profondeur, meilleure_valeur, type_borne, meilleur_coup))

    return ResultatRecherche(meilleur_coup, meilleure_valeur, noeuds)


def _evaluer_position(game: Game, evaluer: FonctionEvaluation) -> float:
    """Évalue la position courante du point de vue du joueur au trait.

    Si la partie est terminée, s'appuie sur les scores finaux de `Game` (qui
    incluent l'attribution des graines restantes en cas de famine, de limite
    de coups ou de répétition) plutôt que sur les scores bruts du plateau, qui
    ignoreraient ces graines encore techniquement présentes sur le plateau.
    """
    if game.est_terminee:
        score_sud, score_nord = game.scores
        plateau_final = Board(pits=(0,) * NUM_CASES, score_sud=score_sud, score_nord=score_nord)
        return evaluer(plateau_final, game.joueur_courant)
    return evaluer(game.plateau, game.joueur_courant)


def _ordonner_coups(game: Game, coups: list[Coup], coup_table: Coup | None) -> list[Coup]:
    """Trie les coups pour maximiser les coupures alpha-bêta : le coup connu de
    la table de transposition en tête, puis les captures les plus importantes.
    """

    def cle(coup: Coup) -> tuple[int, int]:
        priorite_table = 0 if coup == coup_table else 1
        captures = -Rules.jouer_coup(game.plateau, game.joueur_courant, coup).graines_capturees
        return (priorite_table, captures)

    return sorted(coups, key=cle)
