"""Tests unitaires pour la construction, sauvegarde et inference du LSTM."""

import json
import numpy as np
import pytest

pytest.importorskip('tensorflow')
from src.lstm_model import construire_lstm
from src.lstm_inference import prevoir_vol_lendemain


def test_forme_de_sortie():
    m = construire_lstm(longueur=30, n_feat=2)
    assert m.predict(np.zeros((4, 30, 2)), verbose=0).shape == (4, 1)


def test_sauvegarde_rechargement(tmp_path):
    from tensorflow import keras
    m = construire_lstm(longueur=30, n_feat=2)
    x = np.random.default_rng(0).normal(size=(3, 30, 2))
    chemin = str(tmp_path / 'm.keras')
    m.save(chemin)
    m2 = keras.models.load_model(chemin)
    assert np.allclose(m.predict(x, verbose=0), m2.predict(x, verbose=0),
                       atol=1e-6)


def test_inference_vol_lendemain(tmp_path):
    m = construire_lstm(longueur=30, n_feat=2)
    chemin_m = str(tmp_path / 'm.keras')
    chemin_meta = str(tmp_path / 'meta.json')
    m.save(chemin_m)
    with open(chemin_meta, 'w', encoding='utf-8') as f:
        json.dump({'longueur': 30, 'echelle': 0.5, 'eps': 1e-4}, f)
    r = np.random.default_rng(1).normal(size=40)
    vol = prevoir_vol_lendemain(r, chemin_m, chemin_meta)
    assert isinstance(vol, float) and np.isfinite(vol) and vol >= 1e-4
    with pytest.raises(ValueError):
        prevoir_vol_lendemain(r[:10], chemin_m, chemin_meta)
