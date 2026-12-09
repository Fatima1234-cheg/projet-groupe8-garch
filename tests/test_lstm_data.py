
"""Tests unitaires pour la préparation des données LSTM."""

import numpy as np

from src.lstm_data import construire_fenetres, separer, echelle


def _donnees():
    """Génère des données artificielles pour les tests."""

    ret = np.arange(100, dtype=float)

    proxy = np.r_[
        np.full(4, np.nan),
        np.arange(96, dtype=float) + 1000
    ]

    return ret, proxy


def test_forme_et_alignement():
    """Vérifie la forme des fenêtres et l'alignement temporel."""

    ret, proxy = _donnees()

    X, y, pos = construire_fenetres(
        ret,
        proxy,
        longueur=30
    )

    # Vérification de la dimension des fenêtres
    assert X.shape[1:] == (30, 2)

    # Vérification de l'alignement temporel
    k = 5

    # La dernière entrée correspond à la veille de la cible
    assert X[k, -1, 0] == ret[pos[k] - 1]

    # La cible correspond au proxy à la position t
    assert y[k] == proxy[pos[k]]


def test_pas_de_nan():
    """Vérifie l'absence de valeurs NaN dans les données."""

    ret, proxy = _donnees()

    X, y, pos = construire_fenetres(ret, proxy)

    assert np.isfinite(X).all()
    assert np.isfinite(y).all()


def test_separation_chronologique():
    """Vérifie la séparation chronologique train/validation/test."""

    pos = np.arange(30, 100)

    tr, va, te = separer(
        pos,
        n_train=80,
        part_val=0.15
    )

    # Vérification de l'absence de chevauchement
    assert not (tr & va).any()
    assert not (tr & te).any()
    assert not (va & te).any()

    # Vérification que chaque observation appartient à un ensemble
    assert (tr | va | te).all()

    # Vérification de l'ordre chronologique
    assert pos[tr].max() < pos[va].min()
    assert pos[va].max() < pos[te].min()



def test_echelle_train_seulement():
    """Vérifie que l'échelle est calculée sur le train uniquement."""

    r = np.r_[
        np.arange(10, dtype=float),
        100 * np.ones(10)
    ]

    # Écart-type calculé uniquement sur le train
    sigma_train = echelle(r[:10])

    # Écart-type calculé sur toutes les données
    sigma_total = np.std(r)

    # Vérifier que les deux échelles sont différentes
    assert sigma_train > 0
    assert sigma_train < sigma_total
