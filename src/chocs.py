"""Etude de reactivite aux chocs (amplitude et delai de reponse)."""
import numpy as np
import pandas as pd


def etude_chocs(ret, prevision, seuil, horizon=5, part_pic=0.9):
    """prevision[t] = volatilite prevue POUR la date t. Choc : |ret[t]| > seuil."""
    r = np.asarray(ret, float)
    f = np.asarray(prevision, float)
    lignes = []
    for t in np.where(np.abs(r) > seuil)[0]:
        if t < 1 or t + horizon >= len(r):
            continue
        apres = f[t + 1:t + horizon + 1]
        pic = apres.max()
        delai = int(np.argmax(apres >= part_pic * pic)) + 1
        lignes.append({'t': int(t), 'amplitude': f[t + 1] / f[t] - 1,
                       'pic_relatif': pic / f[t] - 1, 'delai': delai})
    return pd.DataFrame(lignes, columns=['t', 'amplitude', 'pic_relatif', 'delai'])