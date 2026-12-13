"""Metriques de comparaison des previsions de volatilite."""
import numpy as np


def rmse(y, yhat):
    y, yhat = np.asarray(y, float), np.asarray(yhat, float)
    return float(np.sqrt(np.mean((y - yhat) ** 2)))


def mae(y, yhat):
    y, yhat = np.asarray(y, float), np.asarray(yhat, float)
    return float(np.mean(np.abs(y - yhat)))


def qlike(proxy_var, prev_var, eps=1e-8):
    """QLIKE = moyenne de [ p/f - ln(p/f) - 1 ] (variances)."""
    p = np.maximum(np.asarray(proxy_var, float), eps)
    f = np.maximum(np.asarray(prev_var, float), eps)
    return float(np.mean(p / f - np.log(p / f) - 1))