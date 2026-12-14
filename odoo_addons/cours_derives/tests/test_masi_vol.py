from odoo.tests import tagged
from odoo.tests.common import TransactionCase
from unittest.mock import patch
import numpy as np
import pandas as pd
from odoo.exceptions import UserError

MOD = 'odoo.addons.cours_derives.models.masi_vol.'


@tagged('post_install', '-at_install')
class TestMasiVol(TransactionCase):

    # ---- Tests existants (TP 0 / S3 / S4) ----

    def test_champs_calcules(self):
        rec = self.env['cours.masi_vol'].create({
            'omega': 0.1, 'alpha': 0.1, 'beta': 0.8,
            'vol_1j': 1.0, 'seuil_faible': 0.8, 'seuil_eleve': 1.5,
        })
        self.assertAlmostEqual(rec.persistance, 0.9)
        self.assertTrue(rec.stationnaire)
        self.assertAlmostEqual(rec.variance_long_terme, 1.0)
        self.assertAlmostEqual(rec.vol_annualisee, 252 ** 0.5, places=2)
        self.assertEqual(rec.regime, 'modere')

    def test_non_stationnaire(self):
        rec = self.env['cours.masi_vol'].create({
            'omega': 0.1, 'alpha': 0.5, 'beta': 0.6,
        })
        self.assertFalse(rec.stationnaire)
        self.assertEqual(rec.variance_long_terme, 0.0)

    def test_jauge_et_ecart(self):
        rec = self.env['cours.masi_vol'].create({
            'omega': 0.1, 'alpha': 0.1, 'beta': 0.8, 'vol_1j': 1.0,
            'seuil_faible': 0.8, 'seuil_eleve': 1.5,
            'rang_percentile': 60.0, 'vol_lstm_1j': 1.2,
        })
        self.assertAlmostEqual(rec.ecart_garch_lstm, 0.2)
        self.assertIn('left:60.0%', rec.jauge_html)

    # ---- S5 : boutons LSTM et comparaison (TensorFlow remplacé par un mock) ----

    def _rec(self, **kw):
        vals = {'omega': 0.1, 'alpha': 0.1, 'beta': 0.8, 'vol_1j': 1.0}
        vals.update(kw)
        return self.env['cours.masi_vol'].create(vals)

    def test_bouton_lstm_stocke_la_prevision(self):
        rec = self._rec()
        df = pd.DataFrame({'ret': np.random.default_rng(0).normal(size=300)})
        with patch(MOD + 'preparer_rendements', return_value=df), \
             patch(MOD + 'prevoir_vol_lendemain', return_value=1.25), \
             patch(MOD + 'os.path.exists', return_value=True):
            rec.action_estimer_lstm()
        self.assertAlmostEqual(rec.vol_lstm_1j, 1.25)
        self.assertAlmostEqual(rec.ecart_garch_lstm, 0.25)
        self.assertTrue(rec.date_lstm)
        self.assertGreaterEqual(rec.temps_lstm_ms, 0.0)

    def test_bouton_lstm_modele_absent(self):
        rec = self._rec()
        with patch(MOD + 'os.path.exists', return_value=False):
            with self.assertRaises(UserError):
                rec.action_estimer_lstm()

    def test_bouton_lstm_historique_trop_court(self):
        rec = self._rec()
        df = pd.DataFrame({'ret': [0.1, 0.2]})
        with patch(MOD + 'preparer_rendements', return_value=df), \
             patch(MOD + 'prevoir_vol_lendemain',
                   side_effect=ValueError('Il faut au moins 30 rendements.')), \
             patch(MOD + 'os.path.exists', return_value=True):
            with self.assertRaises(UserError):
                rec.action_estimer_lstm()

    def test_bouton_lstm_tensorflow_absent(self):
        rec = self._rec()
        df = pd.DataFrame({'ret': np.zeros(300)})
        with patch(MOD + 'preparer_rendements', return_value=df), \
             patch(MOD + 'prevoir_vol_lendemain',
                   side_effect=ImportError('No module named tensorflow')), \
             patch(MOD + 'os.path.exists', return_value=True):
            with self.assertRaises(UserError):
                rec.action_estimer_lstm()

    def test_meilleur_modele_calcule(self):
        rec = self._rec(rmse_garch=0.5, rmse_lstm=0.4)
        self.assertEqual(rec.meilleur_modele, 'lstm')
        rec.rmse_lstm = 0.6
        self.assertEqual(rec.meilleur_modele, 'garch')

    def test_charger_comparaison(self):
        rec = self._rec()
        faux = {'prev_garch': {'RMSE': 0.5, 'MAE': 0.4, 'QLIKE': 0.3},
                'prev_lstm': {'RMSE': 0.45, 'MAE': 0.42, 'QLIKE': 0.35}}
        with patch(MOD + 'lire_comparaison', return_value=faux), \
             patch(MOD + 'os.path.exists', return_value=True):
            rec.action_charger_comparaison()
        self.assertAlmostEqual(rec.rmse_lstm, 0.45)
        self.assertEqual(rec.meilleur_modele, 'lstm')