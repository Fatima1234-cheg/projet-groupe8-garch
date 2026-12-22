"""Test d'équivalence : l'inférence (appelée par Odoo) doit redonner
les prévisions du notebook 04. Ignoré si TensorFlow ou les fichiers du modèle sont absents."""
import os
import pandas as pd
import pytest

pytest.importorskip('tensorflow')  # ignore ce fichier si TensorFlow n'est pas installé

from src.lstm_inference import prevoir_vol_lendemain

MODELE = 'modeles/lstm_masi.keras'
META = 'modeles/lstm_masi_meta.json'
PREV = 'data/processed/previsions_lstm_test.csv'
RET = 'data/processed/rendements.csv'

pytestmark = pytest.mark.skipif(
    not all(os.path.exists(p) for p in (MODELE, META, PREV, RET)),
    reason='modele ou donnees absents')


def test_inference_identique_a_la_prevision_du_notebook():
    """L'inférence (ce qu'Odoo appellera) doit redonner les prévisions du notebook 04."""
    ret = pd.read_csv(RET, parse_dates=['Date'])
    prev = pd.read_csv(PREV, parse_dates=['Date'])
    for k in (0, len(prev) // 2, len(prev) - 1):
        date = prev['Date'].iloc[k]
        i = int(ret.index[ret['Date'] == date][0])
        v = prevoir_vol_lendemain(ret['ret'].values[:i], MODELE, META)
        assert v == pytest.approx(prev['prev_lstm'].iloc[k], rel=1e-3)