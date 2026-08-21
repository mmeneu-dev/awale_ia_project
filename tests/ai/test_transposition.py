"""Tests de la table de transposition et du hachage de Zobrist."""

import pytest

from awale.ai.transposition import EntreeTable, TableTransposition, TableZobrist, TypeBorne
from awale.core.board import Board, Joueur


def test_hacher_est_deterministe_pour_la_meme_position() -> None:
    zobrist = TableZobrist()
    plateau = Board.initial()
    assert zobrist.hacher(plateau, Joueur.SUD) == zobrist.hacher(plateau, Joueur.SUD)


def test_hacher_distingue_le_joueur_au_trait() -> None:
    zobrist = TableZobrist()
    plateau = Board.initial()
    assert zobrist.hacher(plateau, Joueur.SUD) != zobrist.hacher(plateau, Joueur.NORD)


def test_hacher_distingue_des_plateaux_differents() -> None:
    zobrist = TableZobrist()
    plateau_a = Board(pits=(4,) * 12)
    plateau_b = Board(pits=(3, 5, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4))
    assert zobrist.hacher(plateau_a, Joueur.SUD) != zobrist.hacher(plateau_b, Joueur.SUD)


def test_deux_tables_zobrist_avec_la_meme_graine_sont_identiques() -> None:
    plateau = Board.initial()
    assert TableZobrist(graine=1).hacher(plateau, Joueur.SUD) == TableZobrist(graine=1).hacher(
        plateau, Joueur.SUD
    )


def test_table_transposition_stocke_et_recupere_une_entree() -> None:
    table = TableTransposition()
    entree = EntreeTable(profondeur=3, valeur=1.5, type_borne=TypeBorne.EXACTE, meilleur_coup=2)
    table.enregistrer(42, entree)
    assert table.recuperer(42) == entree
    assert len(table) == 1


def test_table_transposition_renvoie_none_si_absente() -> None:
    assert TableTransposition().recuperer(123) is None


def test_taux_succes_est_zero_sans_acces() -> None:
    assert TableTransposition().taux_succes == 0.0


def test_taux_succes_compte_les_acces_reussis_et_totaux() -> None:
    table = TableTransposition()
    entree = EntreeTable(profondeur=1, valeur=0.0, type_borne=TypeBorne.EXACTE, meilleur_coup=0)
    table.enregistrer(1, entree)

    table.recuperer(1)  # succès
    table.recuperer(2)  # échec
    table.recuperer(1)  # succès

    assert table.acces_totaux == 3
    assert table.acces_reussis == 2
    assert table.taux_succes == pytest.approx(2 / 3)
