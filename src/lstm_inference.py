"""Inférence LSTM : charge le modèle une fois, prédit la vol du lendemain."""
import json
from functools import lru_cache
import numpy as np


@lru_cache(maxsize=2)
def _charger_meta(chemin_meta):
    with open(chemin_meta) as f:
        return json.load(f)


@lru_cache(maxsize=2)
def _charger_modele(chemin_modele):
    from tensorflow import keras  # import tardif : le module s'importe sans TensorFlow
    return keras.models.load_model(chemin_modele)


def preparer_entree(rendements, longueur, echelle):
    """Derniers rendements (%) -> tableau (1, longueur, 2) normalisé. Sans TensorFlow."""
    r = np.asarray(rendements, float)
    if len(r) < longueur:
        raise ValueError(f"Il faut au moins {longueur} rendements.")
    w = r[-longueur:] / echelle
    return np.stack([w, np.abs(w)], axis=1)[None, :, :]


def prevoir_vol_lendemain(rendements, chemin_modele, chemin_meta):
    """Volatilité prédite (en %) à partir des derniers rendements (en %)."""
    meta = _charger_meta(chemin_meta)
    X = preparer_entree(rendements, meta["longueur"], meta["echelle"])
    modele = _charger_modele(chemin_modele)
    y_log = float(modele.predict(X, verbose=0)[0, 0])
    return max(float(np.exp(y_log) - meta["eps"]), meta["eps"])