"""Tests de la classe abstraite Player : instanciation et polymorphisme."""

import pytest

from awale.ai.base import Player
from awale.ai.greedy_player import GreedyPlayer
from awale.ai.random_player import RandomPlayer
from awale.core.game import Game


def test_player_est_abstraite_et_ne_peut_pas_etre_instanciee() -> None:
    with pytest.raises(TypeError):
        Player("Fantôme")  # type: ignore[abstract]


def test_str_renvoie_le_nom_du_joueur() -> None:
    assert str(RandomPlayer("Bob")) == "Bob"


def test_moteur_appelle_choose_move_de_facon_polymorphe() -> None:
    # Le même appel `joueur.choose_move(partie)` doit fonctionner quel que
    # soit le type concret du joueur, sans que l'appelant ne le connaisse.
    partie = Game()
    joueurs: list[Player] = [RandomPlayer(), GreedyPlayer()]
    for joueur in joueurs:
        assert joueur.choose_move(partie) in partie.coups_legaux()
