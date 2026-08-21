"""Tests de bout en bout de la CLI : sous-commandes play, watch, bench."""

import io
import re
import time
from pathlib import Path

import pytest
from rich.console import Console

from awale.ai.greedy_player import GreedyPlayer
from awale.core.board import Board
from awale.core.game import Game
from awale.logging_conf import configurer_logging
from awale.persistence.save_game import sauvegarder_partie
from awale.ui.cli import _derouler_partie, main


def _repondre_toujours_un_coup_legal(prompt: str) -> str:
    """Simule un joueur humain qui lit les coups légaux dans le prompt affiché
    par `HumanPlayer` et en choisit systématiquement le premier."""
    coups = re.search(r"\[([0-9, ]*)\]", prompt).group(1)
    return coups.split(",")[0].strip()


def test_commande_bench_rapide_genere_les_resultats(capsys: pytest.CaptureFixture[str], tmp_path: Path) -> None:
    # --output-dir/--assets-dir : indispensable pour ne pas écraser les vrais
    # résultats du projet (data/results/, docs/assets/) à chaque exécution des tests.
    code = main(
        ["bench", "--quick", "--output-dir", str(tmp_path / "results"), "--assets-dir", str(tmp_path / "assets")]
    )
    assert code == 0
    assert "Terminé" in capsys.readouterr().out
    assert (tmp_path / "results" / "matrice_victoires.csv").exists()
    assert (tmp_path / "assets" / "matrice_victoires.png").exists()


def test_commande_watch_deroule_une_partie_ia_contre_ia() -> None:
    code = main(["watch", "--p1", "random", "--p2", "greedy", "--difficulty", "easy", "--delay", "0"])
    assert code == 0


def test_derouler_partie_respecte_la_pause_entre_les_coups() -> None:
    # Partie quasiment terminée pour que la pause n'allonge pas le test : un
    # seul coup à jouer avant la victoire immédiate de Sud.
    plateau = Board(pits=(0, 0, 0, 0, 0, 1, 1, 4, 4, 4, 4, 4), score_sud=23)
    partie = Game(plateau_initial=plateau)
    console = Console(file=io.StringIO(), force_terminal=False)
    logger = configurer_logging("INFO", None)

    debut = time.monotonic()
    _derouler_partie(partie, GreedyPlayer(), GreedyPlayer(), console, logger, delai=0.05)
    duree = time.monotonic() - debut

    assert partie.est_terminee
    assert duree >= 0.05


def test_commande_play_deroule_une_partie_humain_contre_ia(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("builtins.input", _repondre_toujours_un_coup_legal)
    code = main(["play", "--difficulty", "easy", "--first", "human"])
    assert code == 0


def test_commande_play_sauvegarde_la_partie(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr("builtins.input", _repondre_toujours_un_coup_legal)
    chemin = tmp_path / "partie.json"

    code = main(["play", "--difficulty", "easy", "--first", "ia", "--save", str(chemin)])

    assert code == 0
    assert chemin.exists()


def test_commande_play_reprend_une_partie_sauvegardee(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    plateau = Board(pits=(0, 0, 0, 0, 0, 1, 1, 4, 4, 4, 4, 4), score_sud=23)
    partie = Game(plateau_initial=plateau)
    chemin = tmp_path / "partie.json"
    sauvegarder_partie(partie, chemin)

    monkeypatch.setattr("builtins.input", _repondre_toujours_un_coup_legal)
    code = main(["play", "--difficulty", "easy", "--first", "human", "--load", str(chemin)])

    assert code == 0


def test_commande_play_signale_une_sauvegarde_invalide(tmp_path: Path) -> None:
    chemin = tmp_path / "absent.json"
    code = main(["play", "--load", str(chemin)])
    assert code == 1


def test_sans_sous_commande_affiche_l_aide_et_echoue() -> None:
    assert main([]) == 1


def test_commande_play_gere_proprement_une_fin_de_saisie_inattendue(monkeypatch: pytest.MonkeyPatch) -> None:
    # Ctrl+D (EOF) pendant la saisie humaine ne doit pas laisser remonter de
    # trace Python jusqu'à l'utilisateur.
    def _entree_epuisee(prompt: str) -> str:
        raise EOFError

    monkeypatch.setattr("builtins.input", _entree_epuisee)
    code = main(["play", "--difficulty", "easy", "--first", "human"])
    assert code == 1
