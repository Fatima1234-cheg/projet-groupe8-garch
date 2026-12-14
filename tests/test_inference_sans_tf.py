"""Tests sans TensorFlow : forme/normalisation de l'entrée, erreur historique court,
post-traitement (exp, retrait eps, volatilité toujours positive) avec un faux modèle."""
import json
import numpy as np
import pytest

from src import lstm_inference as li


def test_preparer_entree_forme_et_echelle():
    r = np.arange(1, 41, dtype=float)
    X = li.preparer_entree(r, longueur=30, echelle=2.0)
    assert X.shape == (1, 30, 2)
    assert X[0, -1, 0] == 40 / 2.0  # dernier rendement, normalisé
    assert X[0, 0, 0] == 11 / 2.0   # 30e en partant de la fin
    assert np.all(X[0, :, 1] >= 0)  # canal 2 = valeur absolue


def test_preparer_entree_valeur_absolue():
    X = li.preparer_entree(-np.ones(30), 30, 1.0)
    assert np.all(X[0, :, 0] == -1) and np.all(X[0, :, 1] == 1)


def test_pas_assez_de_rendements():
    with pytest.raises(ValueError):
        li.preparer_entree(np.ones(10), 30, 1.0)


class FauxModele:
    """Remplace Keras : renvoie toujours ln-volatilité = 0, donc vol = exp(0) - eps."""
    def predict(self, X, verbose=0):
        assert X.shape == (1, 30, 2)
        return np.array([[0.0]])


def test_prevoir_vol_lendemain_postraitement(tmp_path, monkeypatch):
    meta = tmp_path / "meta.json"
    meta.write_text(json.dumps({"longueur": 30, "echelle": 1.5, "eps": 1e-4}))
    li._charger_meta.cache_clear()
    monkeypatch.setattr(li, "_charger_modele", lambda chemin: FauxModele())
    v = li.prevoir_vol_lendemain(np.ones(50), "modele_factice", str(meta))
    assert v == pytest.approx(1.0 - 1e-4)


def test_vol_toujours_positive(tmp_path, monkeypatch):
    class TresNegatif:
        def predict(self, X, verbose=0):
            return np.array([[-50.0]])

    meta = tmp_path / "meta2.json"
    meta.write_text(json.dumps({"longueur": 30, "echelle": 1.0, "eps": 1e-4}))
    li._charger_meta.cache_clear()
    monkeypatch.setattr(li, "_charger_modele", lambda chemin: TresNegatif())
    assert li.prevoir_vol_lendemain(np.ones(30), "m", str(meta)) >= 1e-4