from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged('post_install', '-at_install')
class TestMasiVol(TransactionCase):

    def test_champs_calcules(self):
        rec = self.env['cours.masi_vol'].create({
            'omega': 0.1, 'alpha': 0.1, 'beta': 0.8,
            'vol_1j': 1.0, 'seuil_faible': 0.8, 'seuil_eleve': 1.5,
        })
        self.assertAlmostEqual(rec.persistance, 0.9)
        self.assertTrue(rec.stationnaire)
        self.assertAlmostEqual(rec.variance_long_terme, 1.0)
        self.assertAlmostEqual(rec.vol_annualisee, 252 ** 0.5)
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