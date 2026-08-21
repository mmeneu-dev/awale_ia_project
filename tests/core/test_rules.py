"""Tests des règles pures : semis, captures en chaîne, famine, grand chelem."""

import pytest

from awale.core.board import Board, Joueur
from awale.core.exceptions import CoupIllegalError
from awale.core.rules import Rules


def test_semis_simple_depose_une_graine_par_case_suivante() -> None:
    plateau = Board.initial()
    resultat = Rules.jouer_coup(plateau, Joueur.SUD, 0)
    assert resultat.plateau.pits == (0, 5, 5, 5, 5, 4, 4, 4, 4, 4, 4, 4)
    assert resultat.cases_capturees == ()


def test_semis_saute_la_case_de_depart_si_douze_graines_ou_plus() -> None:
    plateau = Board(pits=(12, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0))
    resultat = Rules.jouer_coup(plateau, Joueur.SUD, 0)
    assert resultat.plateau.pits[0] == 0
    assert resultat.plateau.pits == (0, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1)


def test_semis_fait_un_tour_complet_du_plateau() -> None:
    plateau = Board(pits=(13, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0))
    resultat = Rules.jouer_coup(plateau, Joueur.SUD, 0)
    assert resultat.plateau.pits == (0, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1)
    assert sum(resultat.plateau.pits) == 13


def test_capture_simple_dans_le_camp_adverse() -> None:
    plateau = Board(pits=(0, 0, 0, 0, 0, 1, 1, 4, 0, 0, 0, 0))
    resultat = Rules.jouer_coup(plateau, Joueur.SUD, 5)
    assert resultat.cases_capturees == (6,)
    assert resultat.graines_capturees == 2
    assert resultat.plateau.pits[6] == 0
    assert resultat.plateau.pits[7] == 4
    assert resultat.plateau.score_sud == 2


def test_capture_en_chaine_remonte_tant_que_deux_ou_trois_graines() -> None:
    plateau = Board(pits=(0, 0, 0, 0, 0, 4, 1, 1, 2, 1, 5, 0))
    resultat = Rules.jouer_coup(plateau, Joueur.SUD, 5)
    assert resultat.cases_capturees == (9, 8, 7, 6)
    assert resultat.graines_capturees == 9
    assert resultat.plateau.pits[6:10] == (0, 0, 0, 0)
    assert resultat.plateau.pits[10] == 5
    assert resultat.plateau.score_sud == 9


def test_capture_interdite_dans_son_propre_camp() -> None:
    plateau = Board(pits=(1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0))
    resultat = Rules.jouer_coup(plateau, Joueur.SUD, 0)
    assert resultat.cases_capturees == ()
    assert resultat.plateau.pits[1] == 2
    assert resultat.plateau.score_sud == 0


def test_grand_chelem_est_legal_mais_ne_capture_rien() -> None:
    plateau = Board(pits=(0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0))
    resultat = Rules.jouer_coup(plateau, Joueur.SUD, 5)
    assert resultat.grand_chelem_evite is True
    assert resultat.cases_capturees == ()
    assert resultat.graines_capturees == 0
    assert resultat.plateau.pits[6] == 2
    assert resultat.plateau.score_sud == 0


def test_famine_exclut_les_coups_qui_ne_nourrissent_pas_adversaire() -> None:
    plateau = Board(pits=(1, 0, 0, 0, 0, 3, 0, 0, 0, 0, 0, 0))
    assert Rules.coups_legaux(plateau, Joueur.SUD) == [5]


def test_famine_autorise_tous_les_coups_si_adversaire_a_des_graines() -> None:
    plateau = Board.initial()
    assert Rules.coups_legaux(plateau, Joueur.SUD) == [0, 1, 2, 3, 4, 5]


def test_famine_sans_coup_possible_donne_une_liste_vide() -> None:
    plateau = Board(pits=(1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0))
    assert Rules.coups_legaux(plateau, Joueur.SUD) == []


def test_jouer_coup_refuse_une_case_hors_du_camp_du_joueur() -> None:
    plateau = Board.initial()
    with pytest.raises(CoupIllegalError):
        Rules.jouer_coup(plateau, Joueur.SUD, 6)


def test_jouer_coup_refuse_une_case_vide() -> None:
    plateau = Board(pits=(0, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4))
    with pytest.raises(CoupIllegalError):
        Rules.jouer_coup(plateau, Joueur.SUD, 0)
