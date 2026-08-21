"""Tests de bout en bout de MinimaxPlayer : légalité, tactique, robustesse."""

import pytest

from awale.ai.evaluation import evaluer
from awale.ai.minimax_player import MinimaxPlayer
from awale.ai.search import negamax_alpha_beta
from awale.core.board import Board, Joueur
from awale.core.exceptions import CoupIllegalError
from awale.core.game import Game


def test_minimax_player_retourne_toujours_un_coup_legal(positions_aleatoires: list[Game]) -> None:
    joueur = MinimaxPlayer(profondeur_max=2, temps_max_secondes=5.0)
    for partie in positions_aleatoires[:60]:
        coup = joueur.choose_move(partie)
        assert coup in partie.coups_legaux()


def test_minimax_player_trouve_un_gain_force_en_un_coup() -> None:
    # case 0 ne capture rien (case1 dans son propre camp) ; case 5 capture 2 graines.
    plateau = Board(pits=(1, 0, 0, 0, 0, 1, 1, 4, 4, 4, 4, 4))
    partie = Game(plateau_initial=plateau)
    joueur = MinimaxPlayer(profondeur_max=3, temps_max_secondes=5.0)
    assert joueur.choose_move(partie) == 5


def test_minimax_player_evite_un_coup_perdant_grace_a_l_anticipation() -> None:
    # Position réelle (issue d'une partie aléatoire) où le choix myope (profondeur 1)
    # diverge du choix avec anticipation (profondeur 4) ; un oracle profond confirme
    # que le choix anticipé mène à une position nettement meilleure.
    plateau = Board(pits=(2, 7, 0, 2, 8, 8, 6, 6, 1, 6, 0, 2))

    partie_myope = Game(plateau_initial=plateau, joueur_initial=Joueur.NORD)
    coup_myope = MinimaxPlayer(profondeur_max=1, temps_max_secondes=5.0).choose_move(partie_myope)

    partie_anticipee = Game(plateau_initial=plateau, joueur_initial=Joueur.NORD)
    coup_anticipe = MinimaxPlayer(profondeur_max=4, temps_max_secondes=5.0).choose_move(partie_anticipee)

    assert coup_myope != coup_anticipe

    def ev(p: Board, j: Joueur) -> float:
        return evaluer(p, j)

    def valeur_oracle(coup: int) -> float:
        partie = Game(plateau_initial=plateau, joueur_initial=Joueur.NORD)
        partie.apply_move(coup)
        return -negamax_alpha_beta(partie, 5, ev).valeur

    assert valeur_oracle(coup_anticipe) > valeur_oracle(coup_myope)


def test_minimax_player_refuse_de_jouer_sur_une_partie_terminee() -> None:
    plateau = Board(pits=(1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0))
    partie = Game(plateau_initial=plateau)
    with pytest.raises(CoupIllegalError):
        MinimaxPlayer().choose_move(partie)


def test_minimax_player_rejette_une_profondeur_max_invalide() -> None:
    with pytest.raises(ValueError):
        MinimaxPlayer(profondeur_max=0)


def test_minimax_player_respecte_la_limite_de_temps_entre_deux_profondeurs() -> None:
    joueur = MinimaxPlayer(profondeur_max=8, temps_max_secondes=0.0)
    joueur.choose_move(Game())
    assert joueur.derniere_recherche.profondeur_atteinte == 1


def test_minimax_player_met_a_jour_ses_statistiques_de_recherche() -> None:
    joueur = MinimaxPlayer(profondeur_max=3, temps_max_secondes=5.0)
    joueur.choose_move(Game())
    assert joueur.derniere_recherche.profondeur_atteinte == 3
    assert joueur.derniere_recherche.noeuds_explores > 0
    assert joueur.statistiques.nombre_coups_joues == 1
