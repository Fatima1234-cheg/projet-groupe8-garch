import numpy as np
import pandas as pd
import pytest
from src.garch_model import simuler_garch
from src.garch_service import preparer_rendements, estimer

@pytest.fixture(scope='module')
def sortie():
    r = simuler_garch(n=1500)
    dates = pd.bdate_range('2018-01-01', periods=len(r))
    df = pd.DataFrame({'Date': dates, 'ret': r})
    return estimer(df, dist='normal', horizon=10, n_hist=250)

def test_cles_presentes(sortie):
    for k in ['omega', 'alpha', 'beta', 'vol_1j', 'vol_5j', 'vol_10j',
              'seuil_faible', 'seuil_eleve', 'rang_percentile',
              'hist_dates', 'hist_vol', 'prev_dates', 'prev_vol']:
        assert k in sortie

def test_volatilites_croissantes(sortie):
    assert 0 < sortie['vol_1j'] < sortie['vol_5j'] < sortie['vol_10j']

def test_vol_1j_egale_premiere_prevision(sortie):
    assert abs(sortie['vol_1j'] - sortie['prev_vol'][0]) < 1e-9

def test_seuils_ordonnes(sortie):
    assert 0 < sortie['seuil_faible'] < sortie['seuil_eleve']

def test_rang_percentile_borne(sortie):
    assert 0 <= sortie['rang_percentile'] <= 100

def test_longueurs_et_dates(sortie):
    assert len(sortie['hist_vol']) == len(sortie['hist_dates']) == 250
    assert len(sortie['prev_vol']) == len(sortie['prev_dates']) == 10
    assert sortie['prev_dates'][0] > sortie['hist_dates'][-1]

def test_fenetre_sur_csv_reel():
    df = preparer_rendements('data/raw/masi_historique.csv', fenetre=200)
    assert len(df) == 200
    assert np.isfinite(df['ret']).all()
