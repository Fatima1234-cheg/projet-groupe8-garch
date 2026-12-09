
"""Préparation des fenêtres pour le LSTM (sans dépendance à TensorFlow)."""

import numpy as np


def construire_fenetres(ret, proxy, longueur=30):
    """
    Construit les fenêtres temporelles pour le LSTM.

    X[k] = rendements des jours t-longueur à t-1 :
           (ret, |ret|)

    y[k] = proxy[t]

    pos[k] = position t de la cible.

    Retourne :
        X   : tableau de forme (m, longueur, 2)
        y   : tableau de forme (m,)
        pos : tableau de forme (m,)
    """

    r = np.asarray(ret, dtype=float)
    p = np.asarray(proxy, dtype=float)

    if len(r) != len(p):
        raise ValueError("ret et proxy doivent avoir la même longueur.")

    if longueur <= 0:
        raise ValueError("La longueur des fenêtres doit être positive.")

    X, y, pos = [], [], []

    for t in range(longueur, len(r)):

        # Ignorer les cibles manquantes
        if np.isnan(p[t]):
            continue

        # Fenêtre des rendements passés
        w = r[t - longueur:t]

        # Vérifier que la fenêtre ne contient pas de NaN
        if np.isnan(w).any():
            continue

        # Deux variables explicatives : rendement et rendement absolu
        X.append(np.stack([w, np.abs(w)], axis=1))

        # Variable cible
        y.append(p[t])

        # Position temporelle de la cible
        pos.append(t)

    return (
        np.asarray(X, dtype=float).reshape(-1, longueur, 2),
        np.asarray(y, dtype=float),
        np.asarray(pos, dtype=int)
    )


def separer(pos, n_train, part_val=0.15):
    """
    Sépare les données en ensembles train, validation et test.

    La séparation respecte l'ordre chronologique.

    Args:
        pos      : positions temporelles des cibles.
        n_train  : début de la période de test.
        part_val : proportion de validation dans le train.

    Returns:
        train, val, test : masques booléens.
    """

    pos = np.asarray(pos)

    if not 0 <= part_val < 1:
        raise ValueError("part_val doit être compris entre 0 et 1.")

    # Ensemble de test
    test = pos >= n_train

    # Indices de la période d'entraînement
    idx_train = np.where(~test)[0]

    # Nombre d'observations de validation
    n_val = int(len(idx_train) * part_val)

    val = np.zeros(len(pos), dtype=bool)

    if n_val > 0:
        val[idx_train[-n_val:]] = True

    # Ensemble d'entraînement
    train = ~test & ~val

    return train, val, test


def echelle(r_train):
    """
    Calcule l'écart-type des rendements sur le train uniquement.

    Cet écart-type servira à normaliser les données.
    """

    r_train = np.asarray(r_train, dtype=float)

    if r_train.size == 0:
        raise ValueError("Les données d'entraînement sont vides.")

    if np.isnan(r_train).any():
        raise ValueError("Les données d'entraînement contiennent des NaN.")

    sigma = float(np.std(r_train))

    if sigma == 0:
        raise ValueError("L'écart-type est nul : normalisation impossible.")

    return sigma
