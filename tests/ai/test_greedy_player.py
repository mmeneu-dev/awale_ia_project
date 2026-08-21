"""Tests du joueur glouton : légalité systématique et préférence de capture."""

import pytest

from awale.ai.greedy_player import GreedyPlayer
from awale.core.board import Board
from awale.core.exceptions import CoupIllegalError
from awale.core.game import Game


def test_greedy_player_retourne_toujours_un_coup_legal(positions_aleatoires: list[Game]) -> None:
    joueur = GreedyPlayer()
    for partie in positions_aleatoires:
        coup = joueur.choose_move(partie)
        assert coup in partie.coups_legaux()


def test_greedy_player_prefere_le_coup_qui_capture_le_plus() -> None:
    # case 0 ne capture rien (case1 dans son propre camp) ; case 5 capture 2 graines.
    plateau = Board(pits=(1, 0, 0, 0, 0, 1, 1, 4, 4, 4, 4, 4))
    partie = Game(plateau_initial=plateau)
    joueur = GreedyPlayer()
    assert joueur.choose_move(partie) == 5


def test_greedy_player_incremente_ses_statistiques() -> None:
    joueur = GreedyPlayer()
    partie = Game()
    joueur.choose_move(partie)
    assert joueur.statistiques.nombre_coups_joues == 1


def test_greedy_player_refuse_de_jouer_sur_une_partie_sans_coup_legal() -> None:
    plateau = Board(pits=(1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0))
    partie = Game(plateau_initial=plateau)
    assert partie.est_terminee
    with pytest.raises(CoupIllegalError):
        GreedyPlayer().choose_move(partie)
