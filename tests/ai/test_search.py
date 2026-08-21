"""Tests du moteur de recherche : équivalence négamax/alpha-bêta, élagage, TT."""

from awale.ai.evaluation import evaluer
from awale.ai.search import negamax, negamax_alpha_beta
from awale.ai.transposition import EntreeTable, TableTransposition, TableZobrist, TypeBorne
from awale.core.board import Board, Joueur
from awale.core.game import Game


def _evaluer(plateau: Board, joueur: Joueur) -> float:
    return evaluer(plateau, joueur)


def test_alpha_beta_et_minimax_nu_donnent_la_meme_valeur(positions_aleatoires: list[Game]) -> None:
    for partie in positions_aleatoires[:30]:
        profondeur = 3
        resultat_nu = negamax(
            Game(plateau_initial=partie.plateau, joueur_initial=partie.joueur_courant), profondeur, _evaluer
        )
        resultat_ab = negamax_alpha_beta(
            Game(plateau_initial=partie.plateau, joueur_initial=partie.joueur_courant), profondeur, _evaluer
        )
        assert resultat_nu.valeur == resultat_ab.valeur


def test_alpha_beta_explore_moins_ou_autant_de_noeuds_que_le_minimax_nu() -> None:
    profondeur = 4
    resultat_nu = negamax(Game(), profondeur, _evaluer)
    resultat_ab = negamax_alpha_beta(Game(), profondeur, _evaluer)
    assert resultat_ab.noeuds_explores < resultat_nu.noeuds_explores
    assert resultat_ab.valeur == resultat_nu.valeur


def test_table_de_transposition_ne_change_pas_le_resultat(positions_aleatoires: list[Game]) -> None:
    for partie in positions_aleatoires[:30]:
        profondeur = 3
        sans_table = negamax_alpha_beta(
            Game(plateau_initial=partie.plateau, joueur_initial=partie.joueur_courant), profondeur, _evaluer
        )
        avec_table = negamax_alpha_beta(
            Game(plateau_initial=partie.plateau, joueur_initial=partie.joueur_courant),
            profondeur,
            _evaluer,
            table=TableTransposition(),
            zobrist=TableZobrist(),
        )
        assert sans_table.valeur == avec_table.valeur


def test_table_de_transposition_se_remplit_pendant_la_recherche() -> None:
    table = TableTransposition()
    negamax_alpha_beta(Game(), 3, _evaluer, table=table, zobrist=TableZobrist())
    assert len(table) > 0


def test_entree_borne_superieure_provoque_une_coupure_alpha_beta() -> None:
    # Une borne supérieure très basse, déjà connue de la table, doit resserrer
    # beta au point de couper immédiatement la recherche (alpha >= beta).
    partie = Game()
    zobrist = TableZobrist()
    table = TableTransposition()
    empreinte = zobrist.hacher(partie.plateau, partie.joueur_courant)
    entree = EntreeTable(profondeur=10, valeur=-100.0, type_borne=TypeBorne.BORNE_SUPERIEURE, meilleur_coup=0)
    table.enregistrer(empreinte, entree)

    resultat = negamax_alpha_beta(partie, 3, _evaluer, alpha=-50.0, beta=1000.0, table=table, zobrist=zobrist)

    assert resultat.meilleur_coup == 0
    assert resultat.valeur == -100.0
    assert resultat.noeuds_explores == 1


def test_recherche_sur_partie_terminee_ne_propose_aucun_coup() -> None:
    plateau = Board(pits=(1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0))
    partie = Game(plateau_initial=plateau)
    assert partie.est_terminee
    resultat = negamax_alpha_beta(partie, 3, _evaluer)
    assert resultat.meilleur_coup is None
