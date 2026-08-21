"""Tests des graphiques de benchmark : génération sans erreur, fichiers produits."""

from pathlib import Path

from awale.benchmark.plots import (
    generer_tous_les_graphiques,
    graphique_efficacite_elagage,
    graphique_force_par_profondeur,
    graphique_matrice_victoires,
    graphique_temps_reflexion,
)
from awale.benchmark.tournament import (
    MesureElagage,
    MesureForce,
    MesureTemps,
    ResultatsBenchmark,
    StatistiquesDuel,
)


def test_graphique_efficacite_elagage_cree_un_fichier(tmp_path: Path) -> None:
    chemin = tmp_path / "elagage.png"
    graphique_efficacite_elagage([MesureElagage(1, 7, 7), MesureElagage(2, 43, 18)], chemin)
    assert chemin.exists() and chemin.stat().st_size > 0


def test_graphique_temps_reflexion_cree_un_fichier(tmp_path: Path) -> None:
    chemin = tmp_path / "temps.png"
    graphique_temps_reflexion([MesureTemps(1, 0.01), MesureTemps(2, 0.05)], chemin)
    assert chemin.exists() and chemin.stat().st_size > 0


def test_graphique_force_par_profondeur_cree_un_fichier(tmp_path: Path) -> None:
    chemin = tmp_path / "force.png"
    graphique_force_par_profondeur([MesureForce(4, 2, 7, 2, 1)], chemin)
    assert chemin.exists() and chemin.stat().st_size > 0


def test_graphique_matrice_victoires_cree_un_fichier(tmp_path: Path) -> None:
    chemin = tmp_path / "matrice.png"
    matrice = {("a", "b"): StatistiquesDuel(victoires_a=6, victoires_b=3, egalites=1)}
    graphique_matrice_victoires(matrice, chemin)
    assert chemin.exists() and chemin.stat().st_size > 0


def test_generer_tous_les_graphiques_cree_les_quatre_fichiers(tmp_path: Path) -> None:
    resultats = ResultatsBenchmark(
        matrice={("a", "b"): StatistiquesDuel(victoires_a=1, victoires_b=1, egalites=0)},
        elagage=[MesureElagage(1, 7, 7)],
        temps=[MesureTemps(1, 0.01)],
        taux_succes_tt=0.3,
        force=[MesureForce(2, 1, 1, 1, 0)],
    )
    generer_tous_les_graphiques(resultats, tmp_path)

    fichiers_attendus = {
        "matrice_victoires.png",
        "efficacite_elagage.png",
        "temps_reflexion.png",
        "force_par_profondeur.png",
    }
    assert fichiers_attendus <= {chemin.name for chemin in tmp_path.iterdir()}
