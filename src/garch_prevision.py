
"""Prévisions GARCH(1,1) à 1 jour avec paramètres fixes."""

import numpy as np


def variances_1j(r, mu, omega, alpha, beta, s2_init=None):
    """
    s2[t] = variance prévue pour t+1 sachant les rendements
    jusqu'au jour t.

    Formule :
        sigma2[t+1] = omega + alpha * eps[t]**2 + beta * sigma2[t]

    """

    r = np.asarray(r, dtype=float)

    # Initialisation de la variance
    courant = (
        omega / (1 - alpha - beta)
        if s2_init is None
        else s2_init
    )

    # Tableau des variances prévues
    s2 = np.empty(len(r), dtype=float)

    # Calcul récursif GARCH(1,1)
    for t in range(len(r)):

        # Innovation du modèle
        eps = r[t] - mu

        # Variance prévue à un jour
        courant = omega + alpha * eps * eps + beta * courant

        s2[t] = courant

    return s2
