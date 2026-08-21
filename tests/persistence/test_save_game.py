"""Tests de la sauvegarde/reprise JSON d'une partie."""

from pathlib import Path

import pytest

from awale.core.board import Board, Joueur
from awale.core.exceptions import PartieSauvegardeeInvalideError
from awale.core.game import Game
from awale.persistence.save_game import charger_partie, sauvegarder_partie


def test_sauvegarder_puis_charger_restaure_le_plateau_et_le_joueur(tmp_path: Path) -> None:
    plateau = Board(pits=(1, 2, 3, 4, 5, 6, 0, 1, 2, 3, 4, 5), score_sud=9, score_nord=4)
    partie = Game(plateau_initial=plateau, joueur_initial=Joueur.NORD)
    chemin = tmp_path / "partie.json"

    sauvegarder_partie(partie, chemin)
    partie_chargee = charger_partie(chemin)

    assert partie_chargee.plateau == partie.plateau
    assert partie_chargee.joueur_courant is Joueur.NORD


def test_charger_partie_conserve_la_limite_de_coups_totale(tmp_path: Path) -> None:
    partie = Game(limite_coups=10)
    partie.apply_move(0)
    partie.apply_move(6)
    chemin = tmp_path / "partie.json"

    sauvegarder_partie(partie, chemin)
    partie_chargee = charger_partie(chemin)

    assert partie.nombre_coups_joues == 2
    assert partie_chargee.limite_coups == 8


def test_partie_chargee_peut_continuer_a_etre_jouee(tmp_path: Path) -> None:
    partie = Game()
    partie.apply_move(0)
    chemin = tmp_path / "partie.json"
    sauvegarder_partie(partie, chemin)

    partie_chargee = charger_partie(chemin)
    coup = partie_chargee.coups_legaux()[0]
    partie_chargee.apply_move(coup)  # ne doit lever aucune exception

    assert partie_chargee.nombre_coups_joues == 1


def test_charger_partie_leve_une_erreur_dediee_si_fichier_absent(tmp_path: Path) -> None:
    with pytest.raises(PartieSauvegardeeInvalideError):
        charger_partie(tmp_path / "absent.json")


def test_charger_partie_leve_une_erreur_dediee_si_cle_manquante(tmp_path: Path) -> None:
    chemin = tmp_path / "incomplet.json"
    chemin.write_text('{"pits": [4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4]}', encoding="utf-8")
    with pytest.raises(PartieSauvegardeeInvalideError):
        charger_partie(chemin)


def test_charger_partie_leve_une_erreur_dediee_si_json_invalide(tmp_path: Path) -> None:
    chemin = tmp_path / "corrompu.json"
    chemin.write_text("{ceci n'est pas du json", encoding="utf-8")
    with pytest.raises(PartieSauvegardeeInvalideError):
        charger_partie(chemin)
