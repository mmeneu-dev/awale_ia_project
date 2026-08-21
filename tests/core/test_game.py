"""Tests de l'orchestration de partie : tours, fin de partie, undo/apply."""

import pytest

from awale.core.board import Board, Joueur
from awale.core.exceptions import (
    CoupIllegalError,
    HistoriqueVideError,
    IndexCaseInvalideError,
    PartieTermineeError,
)
from awale.core.game import Game, StatutPartie


def test_partie_initiale_est_en_cours_et_sud_commence() -> None:
    partie = Game()
    assert partie.statut is StatutPartie.EN_COURS
    assert partie.joueur_courant is Joueur.SUD
    assert partie.plateau == Board.initial()


def test_apply_move_alterne_le_joueur_courant() -> None:
    partie = Game()
    partie.apply_move(0)
    assert partie.joueur_courant is Joueur.NORD


def test_apply_move_refuse_un_coup_illegal() -> None:
    partie = Game()
    with pytest.raises(CoupIllegalError):
        partie.apply_move(6)  # case de Nord, ce n'est pas son tour


def test_apply_move_refuse_un_indice_de_case_hors_limites() -> None:
    partie = Game()
    with pytest.raises(IndexCaseInvalideError):
        partie.apply_move(12)


def test_gagnant_est_none_tant_que_la_partie_est_en_cours() -> None:
    partie = Game()
    assert partie.gagnant is None


def test_apply_move_refuse_apres_fin_de_partie() -> None:
    plateau = Board(pits=(0, 0, 0, 0, 0, 1, 1, 4, 4, 4, 4, 4), score_sud=24)
    partie = Game(plateau_initial=plateau)
    partie.apply_move(5)  # capture 2 graines -> 26 points, victoire immédiate
    assert partie.est_terminee
    with pytest.raises(PartieTermineeError):
        partie.apply_move(0)


def test_undo_move_restaure_exactement_l_etat_precedent() -> None:
    partie = Game()
    plateau_avant = partie.plateau
    partie.apply_move(0)
    partie.undo_move()
    assert partie.plateau == plateau_avant
    assert partie.joueur_courant is Joueur.SUD
    assert partie.nombre_coups_joues == 0


def test_undo_move_sans_historique_leve_une_erreur() -> None:
    partie = Game()
    with pytest.raises(HistoriqueVideError):
        partie.undo_move()


def test_victoire_sud_des_que_le_seuil_de_25_graines_est_atteint() -> None:
    plateau = Board(pits=(0, 0, 0, 0, 0, 1, 1, 4, 4, 4, 4, 4), score_sud=23)
    partie = Game(plateau_initial=plateau)
    partie.apply_move(5)
    assert partie.statut is StatutPartie.VICTOIRE_SUD
    assert partie.gagnant is Joueur.SUD
    assert partie.scores == (25, 0)


def test_victoire_nord_des_que_le_seuil_de_25_graines_est_atteint() -> None:
    plateau = Board(pits=(1, 4, 4, 4, 4, 4, 0, 0, 0, 0, 0, 1), score_nord=23)
    partie = Game(plateau_initial=plateau, joueur_initial=Joueur.NORD)
    partie.apply_move(11)
    assert partie.statut is StatutPartie.VICTOIRE_NORD
    assert partie.gagnant is Joueur.NORD
    assert partie.scores == (0, 25)


def test_egalite_directe_quand_les_deux_scores_atteignent_vingt_quatre() -> None:
    plateau = Board(pits=(0,) * 12, score_sud=24, score_nord=24)
    partie = Game(plateau_initial=plateau)
    assert partie.statut is StatutPartie.EGALITE


def test_egalite_par_attribution_des_graines_restantes() -> None:
    plateau = Board(pits=(1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0), score_sud=23, score_nord=23)
    partie = Game(limite_coups=1, plateau_initial=plateau)
    partie.apply_move(0)
    assert partie.statut is StatutPartie.EGALITE
    assert partie.scores == (24, 24)


def test_victoire_nord_par_attribution_des_graines_restantes() -> None:
    plateau = Board(pits=(0, 0, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0), score_sud=20, score_nord=20)
    partie = Game(plateau_initial=plateau, joueur_initial=Joueur.NORD)
    assert partie.est_terminee
    assert partie.statut is StatutPartie.VICTOIRE_NORD
    assert partie.scores == (20, 25)


def test_famine_sans_coup_de_secours_termine_la_partie_par_attribution() -> None:
    plateau = Board(pits=(1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), score_sud=10, score_nord=5)
    partie = Game(plateau_initial=plateau)
    assert partie.est_terminee
    assert partie.statut is StatutPartie.VICTOIRE_SUD
    assert partie.scores == (11, 5)


def test_limite_de_coups_termine_la_partie_par_attribution() -> None:
    plateau = Board(pits=(1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0), score_sud=5, score_nord=5)
    partie = Game(limite_coups=1, plateau_initial=plateau)
    partie.apply_move(0)
    assert partie.est_terminee
    assert partie.scores == (6, 6)


def test_position_repetee_coupe_une_fin_de_partie_cyclique() -> None:
    # Une seule graine par camp qui tourne indéfiniment sans jamais capturer :
    # le plateau ne peut que boucler, ce qui doit déclencher la coupure.
    plateau = Board(pits=(1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0))
    partie = Game(limite_coups=500, plateau_initial=plateau)
    coups = 0
    while not partie.est_terminee and coups < 500:
        partie.apply_move(partie.coups_legaux()[0])
        coups += 1
    assert partie.est_terminee
    assert coups < 500  # coupée par répétition, pas par la limite de coups
    assert partie.statut is StatutPartie.EGALITE
    assert partie.scores == (1, 1)
