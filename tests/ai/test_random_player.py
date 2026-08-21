"""Tests du joueur aléatoire : légalité systématique et statistiques."""

import random

import pytest

from awale.ai.random_player import RandomPlayer
from awale.core.board import Board
from awale.core.exceptions import CoupIllegalError
from awale.core.game import Game


def test_random_player_retourne_toujours_un_coup_legal(positions_aleatoires: list[Game]) -> None:
    joueur = RandomPlayer(generateur=random.Random(1))
    for partie in positions_aleatoires:
        coup = joueur.choose_move(partie)
        assert coup in partie.coups_legaux()


def test_random_player_est_reproductible_avec_la_meme_graine() -> None:
    partie = Game()
    coup_a = RandomPlayer(generateur=random.Random(7)).choose_move(partie)
    coup_b = RandomPlayer(generateur=random.Random(7)).choose_move(partie)
    assert coup_a == coup_b


def test_random_player_incremente_ses_statistiques() -> None:
    joueur = RandomPlayer(generateur=random.Random(1))
    partie = Game()
    assert joueur.statistiques.nombre_coups_joues == 0
    joueur.choose_move(partie)
    assert joueur.statistiques.nombre_coups_joues == 1


def test_random_player_refuse_de_jouer_sur_une_partie_sans_coup_legal() -> None:
    # Game termine elle-même la partie dès qu'il n'y a plus de coup légal (famine
    # sans issue) : ce test simule un appelant qui interroge quand même le joueur
    # après coup, pour vérifier un échec explicite plutôt qu'une erreur obscure.
    plateau = Board(pits=(1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0))
    partie = Game(plateau_initial=plateau)
    assert partie.est_terminee
    with pytest.raises(CoupIllegalError):
        RandomPlayer(generateur=random.Random(1)).choose_move(partie)
