import numpy as np
from src.metriques import rmse, mae, qlike


def test_rmse_mae():
    assert abs(rmse([0, 0], [3, 4]) - np.sqrt(12.5)) < 1e-12
    assert abs(mae([0, 0], [3, 4]) - 3.5) < 1e-12


def test_qlike_nul_si_prevision_parfaite():
    v = np.array([1.0, 2.0, 3.0])
    assert abs(qlike(v, v)) < 1e-12


def test_qlike_positif_sinon():
    assert qlike([1.0, 1.0], [2.0, 0.5]) > 0