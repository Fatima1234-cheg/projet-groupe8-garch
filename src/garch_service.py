
"""Service d'estimation GARCH appelé par Odoo (sans dépendance Odoo)."""

import numpy as np
import pandas as pd

from .data_utils import (
    charger_masi,
    nettoyer_masi,
    calculer_rendements,
)

from .garch_model import (
    ajuster_garch,
    extraire_parametres,
    prevoir_volatilites,
)


def preparer_rendements(chemin, fenetre=0):
    """
    Prépare les rendements logarithmiques en pourcentage.

    Args:
        chemin: Chemin du fichier CSV.
        fenetre: Nombre de dernières séances à conserver.
                 0 signifie utiliser tout l'historique.

    Returns:
        DataFrame contenant les rendements préparés.
    """
    df = charger_masi(chemin)
    df = nettoyer_masi(df)
    df = calculer_rendements(df)

    if fenetre > 0:
        df = df.tail(fenetre).reset_index(drop=True)

    return df


def estimer(df, dist='t', horizon=10, n_hist=250):
    """
    Ajuste un modèle GARCH(1,1) et retourne les résultats
    nécessaires à leur enregistrement dans Odoo.

    Args:
        df: DataFrame contenant les rendements.
        dist: Distribution utilisée ('t' ou 'normal').
        horizon: Nombre de jours de prévision.
        n_hist: Nombre d'observations historiques à conserver.

    Returns:
        Dictionnaire contenant les paramètres, les prévisions,
        les seuils et les données historiques.
    """

    # 1. Ajustement du modèle GARCH(1,1)
    res = ajuster_garch(df['ret'], dist=dist)

    # 2. Extraction des paramètres estimés
    p = extraire_parametres(res)

    nu = (
        float(res.params['nu'])
        if 'nu' in res.params.index
        else 0.0
    )

    # 3. Prévision de la volatilité
    prev = prevoir_volatilites(res, horizon=horizon)

    # 4. Calcul des variances futures
    var_h = (
        res.forecast(horizon=horizon)
        .variance.iloc[-1]
        .values
    )

    # 5. Récupération des volatilités historiques
    cond = np.asarray(res.conditional_volatility)

    # 6. Calcul des seuils de volatilité
    q25, q75 = np.percentile(cond, [25, 75])

    # 7. Calcul du rang percentile de la prévision à 1 jour
    rang = float(
        (cond < prev['vol_1j']).mean() * 100
    )

    # 8. Génération des dates futures
    derniere_date = df['Date'].iloc[-1]

    dates_prev = pd.bdate_range(
        derniere_date + pd.Timedelta(days=1),
        periods=horizon,
    )

    # 9. Construction du résultat destiné à Odoo
    return {
        # Paramètres du modèle GARCH
        'mu': p['mu'],
        'omega': p['omega'],
        'alpha': p['alpha'],
        'beta': p['beta'],
        'nu': nu,

        # Prévisions de volatilité
        'vol_1j': prev['vol_1j'],
        'vol_5j': prev['vol_5j'],
        'vol_10j': prev['vol_10j'],

        # Seuils et indicateurs
        'seuil_faible': float(q25),
        'seuil_eleve': float(q75),
        'rang_percentile': rang,

        # Informations générales
        'nb_observations': int(len(df)),
        'date_debut': df['Date'].iloc[0].date(),
        'date_fin': df['Date'].iloc[-1].date(),

        # Historique pour les graphiques
        'hist_dates': [
            d.date() for d in df['Date'].tail(n_hist)
        ],
        'hist_vol': [
            float(x) for x in cond[-n_hist:]
        ],

        # Prévisions pour les graphiques
        'prev_dates': [
            d.date() for d in dates_prev
        ],
        'prev_vol': [
            float(x) for x in np.sqrt(var_h)
        ],
    }
