"""Tests du rendu CLI : le plateau et les messages de fin de partie s'affichent."""

import io

from rich.console import Console

from awale.ai.minimax_player import MinimaxPlayer, StatistiquesRecherche
from awale.core.board import Board
from awale.core.game import Game
from awale.ui.renderer import afficher_fin_partie, afficher_plateau, afficher_reflexion_ia


def _console_capturee() -> tuple[Console, io.StringIO]:
    tampon = io.StringIO()
    return Console(file=tampon, force_terminal=False, width=80), tampon


def test_afficher_plateau_montre_les_graines_et_le_score() -> None:
    console, tampon = _console_capturee()
    afficher_plateau(console, Game())
    sortie = tampon.getvalue()
    assert "Score" in sortie
    assert "Au trait : SUD" in sortie


def test_afficher_fin_partie_montre_le_vainqueur() -> None:
    console, tampon = _console_capturee()
    plateau = Board(pits=(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), score_sud=25, score_nord=10)
    partie = Game(plateau_initial=plateau)
    afficher_fin_partie(console, partie)
    assert "Victoire de Sud" in tampon.getvalue()


def test_afficher_reflexion_ia_montre_coup_et_statistiques() -> None:
    console, tampon = _console_capturee()
    joueur = MinimaxPlayer(nom="Testeur")
    joueur.derniere_recherche = StatistiquesRecherche(
        profondeur_atteinte=4, noeuds_explores=123, temps_ecoule_secondes=0.5
    )
    afficher_reflexion_ia(console, joueur, 3)
    sortie = tampon.getvalue()
    assert "Testeur" in sortie
    assert "case 3" in sortie
    assert "123" in sortie
