"""Tests de la fonction d'évaluation : composantes isolées et symétrie."""

from pathlib import Path

import pytest

from awale.ai.evaluation import (
    Ponderations,
    _cases_grenier,
    _graines_camp,
    _menace_posee,
    _mobilite,
    _proximite_victoire,
    _score_captures,
    evaluer,
)
from awale.core.board import Board, Joueur

CHEMIN_PONDERATIONS = Path(__file__).resolve().parents[2] / "data" / "ponderations_evaluation.yaml"


def test_score_captures_lit_le_score_du_bon_camp() -> None:
    plateau = Board(pits=(4,) * 12, score_sud=7, score_nord=3)
    assert _score_captures(plateau, Joueur.SUD) == 7
    assert _score_captures(plateau, Joueur.NORD) == 3


def test_menace_posee_compte_les_graines_adverses_a_une_ou_deux_graines() -> None:
    plateau = Board(pits=(0, 0, 0, 0, 0, 0, 1, 2, 3, 4, 0, 5))
    # côté Nord vu par Sud : cases 6(1) et 7(2) sont menacées (1+2=3) ; 8,9,11 ne le sont pas.
    assert _menace_posee(plateau, Joueur.SUD) == 3
    assert _menace_posee(plateau, Joueur.NORD) == 0


def test_cases_grenier_compte_les_cases_a_douze_graines_ou_plus() -> None:
    plateau = Board(pits=(12, 0, 0, 0, 0, 0, 15, 0, 0, 0, 0, 0))
    assert _cases_grenier(plateau, Joueur.SUD) == 1
    assert _cases_grenier(plateau, Joueur.NORD) == 1


def test_mobilite_compte_les_coups_legaux_du_camp() -> None:
    plateau = Board(pits=(1, 0, 1, 0, 0, 0, 4, 4, 4, 4, 4, 4))
    assert _mobilite(plateau, Joueur.SUD) == 2
    assert _mobilite(plateau, Joueur.NORD) == 6


def test_graines_camp_compte_les_graines_encore_sur_le_plateau() -> None:
    plateau = Board(pits=(1, 2, 3, 0, 0, 0, 4, 4, 4, 4, 4, 4))
    assert _graines_camp(plateau, Joueur.SUD) == 6
    assert _graines_camp(plateau, Joueur.NORD) == 24


def test_proximite_victoire_croit_plus_vite_que_lineairement() -> None:
    loin = Board(pits=(4,) * 12, score_sud=5)
    proche = Board(pits=(4,) * 12, score_sud=20)
    # un score quatre fois plus grand (20 vs 5) donne une proximité seize fois plus grande (quadratique).
    assert _proximite_victoire(proche, Joueur.SUD) == pytest.approx(16 * _proximite_victoire(loin, Joueur.SUD))


def test_evaluation_est_symetrique_sur_plusieurs_positions() -> None:
    plateaux = [
        Board.initial(),
        Board(pits=(0, 5, 2, 8, 1, 0, 3, 12, 0, 4, 6, 1), score_sud=9, score_nord=4),
        Board(pits=(12, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 12), score_sud=12, score_nord=12),
    ]
    for plateau in plateaux:
        valeur_sud = evaluer(plateau, Joueur.SUD)
        valeur_nord = evaluer(plateau, Joueur.NORD)
        assert valeur_sud == pytest.approx(-valeur_nord)


def test_ponderations_par_defaut_correspondent_au_fichier_yaml() -> None:
    ponderations_fichier = Ponderations.depuis_yaml(CHEMIN_PONDERATIONS)
    assert ponderations_fichier == Ponderations()


def test_ponderations_depuis_yaml_accepte_un_sous_ensemble_de_cles(tmp_path: Path) -> None:
    chemin = tmp_path / "poids_partiels.yaml"
    chemin.write_text("graines_capturees: 99.0\n", encoding="utf-8")
    ponderations = Ponderations.depuis_yaml(chemin)
    assert ponderations.graines_capturees == 99.0
    assert ponderations.mobilite == Ponderations().mobilite
