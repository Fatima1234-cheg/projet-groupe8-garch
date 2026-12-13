import numpy as np
from src.chocs import etude_chocs


def test_choc_detecte_et_mesure():
    ret = np.zeros(30); ret[10] = 5.0
    f = np.ones(30); f[11], f[12], f[13] = 2.0, 3.0, 3.0
    e = etude_chocs(ret, f, seuil=3.0)
    assert len(e) == 1
    assert abs(e['amplitude'][0] - 1.0) < 1e-12
    assert abs(e['pic_relatif'][0] - 2.0) < 1e-12
    assert e['delai'][0] == 2


def test_pas_de_choc():
    assert len(etude_chocs(np.zeros(30), np.ones(30), seuil=3.0)) == 0