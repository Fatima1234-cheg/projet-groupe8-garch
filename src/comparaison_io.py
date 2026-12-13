"""Lecture du tableau de comparaison des modeles (comparaison_modeles.csv, S4)."""
import pandas as pd

COLONNES = ('modele', 'RMSE', 'MAE', 'QLIKE')


def lire_comparaison(chemin):
    """Retourne {modele: {'RMSE': .., 'MAE': .., 'QLIKE': ..}} (cles : prev_garch, prev_lstm, prev_naive)."""
    df = pd.read_csv(chemin)
    manquantes = [c for c in COLONNES if c not in df.columns]
    if manquantes:
        raise ValueError('Colonnes manquantes dans %s : %s' % (chemin, manquantes))
    return {str(l['modele']): {k: float(l[k]) for k in ('RMSE', 'MAE', 'QLIKE')}
            for _, l in df.iterrows()}


def meilleur_modele(resultats, critere='RMSE', candidats=('prev_garch', 'prev_lstm')):
    """Nom du candidat (garch ou lstm) qui minimise le critere."""
    dispo = [m for m in candidats if m in resultats]
    if not dispo:
        raise ValueError('Aucun modele candidat dans les resultats.')
    return min(dispo, key=lambda m: resultats[m][critere]).replace('prev_', '')