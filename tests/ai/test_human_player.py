"""Tests du joueur humain : parsing et validation de la saisie clavier."""

import pytest

from awale.ai.human_player import HumanPlayer
from awale.core.game import Game


def test_human_player_accepte_un_coup_legal(monkeypatch: pytest.MonkeyPatch) -> None:
    partie = Game()
    monkeypatch.setattr("builtins.input", lambda _: "3")
    joueur = HumanPlayer("Testeur")
    assert joueur.choose_move(partie) == 3
    assert joueur.statistiques.nombre_coups_joues == 1


def test_human_player_redemande_apres_une_saisie_non_numerique(monkeypatch: pytest.MonkeyPatch) -> None:
    partie = Game()
    saisies = iter(["azerty", "2"])
    monkeypatch.setattr("builtins.input", lambda _: next(saisies))
    assert HumanPlayer("Testeur").choose_move(partie) == 2


def test_human_player_redemande_apres_une_case_illegale(monkeypatch: pytest.MonkeyPatch) -> None:
    partie = Game()
    saisies = iter(["6", "1"])  # 6 appartient à Nord, ce n'est pas son tour
    monkeypatch.setattr("builtins.input", lambda _: next(saisies))
    assert HumanPlayer("Testeur").choose_move(partie) == 1
