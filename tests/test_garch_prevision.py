
"""Tests unitaires pour le modèle GARCH(1,1)."""

import numpy as np

from src.garch_model import (
    simuler_garch,
    ajuster_garch,
    extraire_parametres
)

from src.garch_prevision import variances_1j


def test_recursion_identique_a_arch():
    """
    Vérifie que la récurrence GARCH(1,1) donne les mêmes
    variances conditionnelles que le modèle arch.
    """

    # Simulation des rendements
    r = simuler_garch(n=2000)

    # Estimation du modèle GARCH(1,1)
    res = ajuster_garch(r, dist='normal')

    # Extraction des paramètres estimés
    p = extraire_parametres(res)

    # Calcul des variances prévues avec notre fonction
    s2 = variances_1j(
        r,
        p['mu'],
        p['omega'],
        p['alpha'],
        p['beta']
    )

    # Variances conditionnelles estimées par arch
    cond = np.asarray(res.conditional_volatility) ** 2

    # Comparaison après élimination du rodage initial
    assert np.allclose(
        s2[300:-1],
        cond[301:],
        rtol=1e-3
    )


def test_variances_positives():
    """
    Vérifie que les variances calculées sont strictement positives.
    """

    # Génération de rendements aléatoires
    r = np.random.default_rng(0).normal(size=200)

    # Calcul des variances GARCH(1,1)
    s2 = variances_1j(
        r,
        mu=0,
        omega=0.1,
        alpha=0.1,
        beta=0.8
    )

    # Vérification de la positivité
    assert (s2 > 0).all()
