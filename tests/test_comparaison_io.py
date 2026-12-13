import pandas as pd
import pytest
from src.comparaison_io import lire_comparaison, meilleur_modele


@pytest.fixture
def csv_comparaison(tmp_path):
    chemin = tmp_path / "comparaison_modeles.csv"
    pd.DataFrame([
        {"modele": "prev_garch", "RMSE": 0.50, "MAE": 0.40, "QLIKE": 0.30, "QLIKE_r2": 1.0},
        {"modele": "prev_lstm", "RMSE": 0.45, "MAE": 0.42, "QLIKE": 0.35, "QLIKE_r2": 1.1},
        {"modele": "prev_naive", "RMSE": 0.60, "MAE": 0.50, "QLIKE": 0.40, "QLIKE_r2": 1.2},
    ]).to_csv(chemin, index=False)
    return str(chemin)


def test_lecture(csv_comparaison):
    res = lire_comparaison(csv_comparaison)
    assert set(res) == {"prev_garch", "prev_lstm", "prev_naive"}
    assert res["prev_lstm"]["RMSE"] == pytest.approx(0.45)


def test_meilleur_modele_selon_critere(csv_comparaison):
    res = lire_comparaison(csv_comparaison)
    assert meilleur_modele(res, "RMSE") == "lstm"
    assert meilleur_modele(res, "MAE") == "garch"
    assert meilleur_modele(res, "QLIKE") == "garch"


def test_colonnes_manquantes(tmp_path):
    chemin = tmp_path / "mauvais.csv"
    pd.DataFrame({"modele": ["a"], "RMSE": [1.0]}).to_csv(chemin, index=False)
    with pytest.raises(ValueError):
        lire_comparaison(str(chemin))


def test_aucun_candidat():
    with pytest.raises(ValueError):
        meilleur_modele({"prev_naive": {"RMSE": 1, "MAE": 1, "QLIKE": 1}})