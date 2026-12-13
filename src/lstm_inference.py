"""Inference LSTM : charge le modele une fois, predit la vol du lendemain."""
import json
from functools import lru_cache
import numpy as np


@lru_cache(maxsize=2)
def _charger(chemin_modele, chemin_meta):
    from tensorflow import keras
    with open(chemin_meta, encoding="utf-8") as f:
        meta = json.load(f)
    return keras.models.load_model(str(chemin_modele)), meta


def prevoir_vol_lendemain(rendements, chemin_modele, chemin_meta):
    """Volatilite predite (en %) a partir des derniers rendements (en %)."""
    modele, meta = _charger(str(chemin_modele), str(chemin_meta))
    L = meta['longueur']
    r = np.asarray(rendements, float)
    if len(r) < L:
        raise ValueError('Il faut au moins %d rendements.' % L)
    recents = r[-L:]
    if not np.isfinite(recents).all():
        raise ValueError('Les %d derniers rendements doivent etre finis.' % L)
    w = recents / meta['echelle']
    X = np.stack([w, np.abs(w)], axis=1)[None, :, :]
    y_log = float(modele.predict(X, verbose=0)[0, 0])
    return max(float(np.exp(y_log) - meta['eps']), meta['eps'])
