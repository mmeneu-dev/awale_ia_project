"""Tests du chargement de la configuration centralisée."""

from pathlib import Path

from awale.config import CHEMIN_CONFIG_PAR_DEFAUT, Configuration


def test_configuration_par_defaut_est_utilisee_si_fichier_absent(tmp_path: Path) -> None:
    configuration = Configuration.depuis_yaml(tmp_path / "absent.yaml")
    assert configuration == Configuration()


def test_config_yaml_du_projet_se_charge_sans_erreur() -> None:
    configuration = Configuration.depuis_yaml(CHEMIN_CONFIG_PAR_DEFAUT)
    assert configuration.niveau_log == "INFO"
    assert "medium" in configuration.difficultes
    assert configuration.difficultes["expert"].profondeur_max == 9


def test_depuis_yaml_ne_remplace_que_les_cles_fournies(tmp_path: Path) -> None:
    chemin = tmp_path / "config_partielle.yaml"
    chemin.write_text("logging:\n  niveau: DEBUG\n", encoding="utf-8")

    configuration = Configuration.depuis_yaml(chemin)

    assert configuration.niveau_log == "DEBUG"
    assert configuration.limite_coups == Configuration().limite_coups
    assert configuration.difficultes == Configuration().difficultes


def test_depuis_yaml_resout_les_chemins_relatifs_a_son_propre_dossier(tmp_path: Path) -> None:
    chemin = tmp_path / "sous_dossier" / "config.yaml"
    chemin.parent.mkdir()
    chemin.write_text("logging:\n  fichier: logs/test.log\n", encoding="utf-8")

    configuration = Configuration.depuis_yaml(chemin)

    assert configuration.fichier_log == chemin.parent / "logs" / "test.log"
