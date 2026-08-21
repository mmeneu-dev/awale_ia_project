"""Tests du plateau : état initial et calculs de base sur les camps."""

from awale.core.board import Board, Joueur, cases_du_joueur, proprietaire_case


def test_plateau_initial_a_quatre_graines_par_case() -> None:
    plateau = Board.initial()
    assert plateau.pits == (4,) * 12
    assert plateau.score_sud == 0
    assert plateau.score_nord == 0


def test_cases_du_joueur_sud_sont_zero_a_cinq() -> None:
    assert list(cases_du_joueur(Joueur.SUD)) == [0, 1, 2, 3, 4, 5]


def test_cases_du_joueur_nord_sont_six_a_onze() -> None:
    assert list(cases_du_joueur(Joueur.NORD)) == [6, 7, 8, 9, 10, 11]


def test_proprietaire_case_correspond_au_bon_camp() -> None:
    assert proprietaire_case(0) is Joueur.SUD
    assert proprietaire_case(5) is Joueur.SUD
    assert proprietaire_case(6) is Joueur.NORD
    assert proprietaire_case(11) is Joueur.NORD


def test_adversaire_est_symetrique() -> None:
    assert Joueur.SUD.adversaire is Joueur.NORD
    assert Joueur.NORD.adversaire is Joueur.SUD


def test_total_graines_de_compte_uniquement_le_camp_du_joueur() -> None:
    plateau = Board.initial()
    assert plateau.total_graines_de(Joueur.SUD) == 24
    assert plateau.total_graines_de(Joueur.NORD) == 24
