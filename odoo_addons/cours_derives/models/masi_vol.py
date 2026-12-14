import logging
import os
import time

from odoo import Command, _, api, fields, models
from odoo.exceptions import UserError, ValidationError

_logger = logging.getLogger(__name__)

try:
    from quant.garch_service import estimer, preparer_rendements
    from quant.garch_utils import (
        annualiser,
        est_stationnaire,
        persistance,
        variance_long_terme,
    )
except ImportError as exc:  # montage Docker absent ou librairie manquante
    _logger.warning('Module quant indisponible : %s', exc)
    estimer = preparer_rendements = None
    annualiser = est_stationnaire = persistance = variance_long_terme = None

try:
    from quant.lstm_inference import prevoir_vol_lendemain
    from quant.comparaison_io import lire_comparaison
except ImportError as exc:  # montage ./src absent
    _logger.warning('Inference LSTM indisponible : %s', exc)
    prevoir_vol_lendemain = lire_comparaison = None

CHEMIN_MODELE = '/mnt/modeles/lstm_masi.keras'
CHEMIN_META = '/mnt/modeles/lstm_masi_meta.json'
CHEMIN_COMPARAISON = '/mnt/data/processed/comparaison_modeles.csv'


class CoursMasiVol(models.Model):
    _name = 'cours.masi_vol'
    _description = 'Prévision de volatilité MASI/MADEX (GARCH)'
    _order = 'date_estimation desc, id desc'

    # ------------------------------------------------------------------
    # Champs de saisie
    # ------------------------------------------------------------------
    name = fields.Char(compute='_compute_name', store=True)
    indice = fields.Selection(
        [('MASI', 'MASI'), ('MADEX', 'MADEX')],
        default='MASI', required=True,
    )
    fichier_csv = fields.Char(
        'Fichier CSV', required=True,
        default='/mnt/data/raw/masi_historique.csv',
    )
    fenetre = fields.Integer(
        'Fenêtre (séances)', default=1000,
        help='Dernières séances utilisées. 0 = tout.',
    )
    distribution = fields.Selection(
        [('t', 'Student-t'), ('normal', 'Normale')],
        default='t', required=True,
    )
    state = fields.Selection(
        [('brouillon', 'Brouillon'), ('estime', 'Estimé')],
        default='brouillon', readonly=True,
    )
    date_estimation = fields.Datetime(readonly=True)
    date_debut = fields.Date(readonly=True)
    date_fin = fields.Date(readonly=True)
    nb_observations = fields.Integer(readonly=True)

    # ------------------------------------------------------------------
    # Paramètres GARCH stockés (remplis par le bouton)
    # ------------------------------------------------------------------
    mu = fields.Float(digits=(16, 6), readonly=True)
    omega = fields.Float(digits=(16, 6), readonly=True)
    alpha = fields.Float(digits=(16, 6), readonly=True)
    beta = fields.Float(digits=(16, 6), readonly=True)
    nu = fields.Float('Degrés de liberté ν', digits=(16, 4), readonly=True)
    vol_1j = fields.Float('Vol. prévue 1 j (%)', digits=(16, 4), readonly=True)
    vol_5j = fields.Float('Vol. cumulée 5 j (%)', digits=(16, 4), readonly=True)
    vol_10j = fields.Float('Vol. cumulée 10 j (%)', digits=(16, 4), readonly=True)
    seuil_faible = fields.Float(digits=(16, 4), readonly=True)
    seuil_eleve = fields.Float(digits=(16, 4), readonly=True)
    rang_percentile = fields.Float(
        'Percentile de volatilité', digits=(16, 1), readonly=True,
    )
    ligne_ids = fields.One2many('cours.masi_vol.ligne', 'masi_vol_id')

    # ------------------------------------------------------------------
    # Champs LSTM (préparés pour S5, remplis plus tard)
    # ------------------------------------------------------------------
    vol_lstm_1j = fields.Float('Vol. LSTM 1 j (%)', digits=(16, 4), readonly=True)
    ecart_garch_lstm = fields.Float(
        'Écart LSTM − GARCH (%)', digits=(16, 4),
        compute='_compute_ecart', store=True,
    )

    # ------------------------------------------------------------------
    # Champs LSTM S5
    # ------------------------------------------------------------------

    date_lstm = fields.Datetime('Date prévision LSTM', readonly=True)
    temps_lstm_ms = fields.Float(
        'Temps prévision LSTM (ms)', digits=(16, 1), readonly=True,
    )

    # Comparaison sur le jeu de test (lue dans comparaison_modeles.csv)
    rmse_garch = fields.Float('RMSE GARCH', digits=(16, 4), readonly=True)
    rmse_lstm = fields.Float('RMSE LSTM', digits=(16, 4), readonly=True)
    mae_garch = fields.Float('MAE GARCH', digits=(16, 4), readonly=True)
    mae_lstm = fields.Float('MAE LSTM', digits=(16, 4), readonly=True)
    qlike_garch = fields.Float('QLIKE GARCH', digits=(16, 4), readonly=True)
    qlike_lstm = fields.Float('QLIKE LSTM', digits=(16, 4), readonly=True)
    meilleur_modele = fields.Selection(
        [('garch', 'GARCH'), ('lstm', 'LSTM')],
        compute='_compute_meilleur_modele', store=True,
    )

    # ------------------------------------------------------------------
    # Champs calculés (@api.depends)
    # ------------------------------------------------------------------
    persistance = fields.Float(
        'Persistance α+β', digits=(16, 4),
        compute='_compute_modele', store=True,
    )
    stationnaire = fields.Boolean(compute='_compute_modele', store=True)
    variance_long_terme = fields.Float(
        'Variance long terme V_L', digits=(16, 6),
        compute='_compute_modele', store=True,
    )
    vol_long_terme = fields.Float(
        'Vol. long terme (%/j)', digits=(16, 4),
        compute='_compute_modele', store=True,
    )
    vol_annualisee = fields.Float(
        'Vol. annualisée (%)', digits=(16, 2),
        compute='_compute_annualisee', store=True,
    )
    regime = fields.Selection(
        [('faible', 'Faible'), ('modere', 'Modérée'), ('eleve', 'Élevée')],
        compute='_compute_regime', store=True,
    )
    gauge_max = fields.Float(compute='_compute_gauge_max')
    jauge_html = fields.Html(compute='_compute_jauge_html', sanitize=False)

    # ------------------------------------------------------------------
    # Computes
    # ------------------------------------------------------------------
    @api.depends('indice', 'date_estimation')
    def _compute_name(self):
        for rec in self:
            if rec.date_estimation:
                rec.name = '%s - %s' % (
                    rec.indice,
                    rec.date_estimation.strftime('%d/%m/%Y %H:%M'),
                )
            else:
                rec.name = 'Nouvelle estimation %s' % (rec.indice or '')

    @api.depends('omega', 'alpha', 'beta')
    def _compute_modele(self):
        for rec in self:
            rec.persistance = float(rec.alpha + rec.beta)
            if est_stationnaire is not None:
                rec.stationnaire = bool(
                    est_stationnaire(rec.omega, rec.alpha, rec.beta)
                )
            else:
                rec.stationnaire = False
            if rec.stationnaire and variance_long_terme is not None:
                rec.variance_long_terme = float(
                    variance_long_terme(rec.omega, rec.alpha, rec.beta)
                )
                rec.vol_long_terme = rec.variance_long_terme ** 0.5
            else:
                rec.variance_long_terme = 0.0
                rec.vol_long_terme = 0.0

    @api.depends('vol_1j')
    def _compute_annualisee(self):
        for rec in self:
            if annualiser is not None and rec.vol_1j:
                rec.vol_annualisee = float(annualiser(rec.vol_1j))
            else:
                rec.vol_annualisee = 0.0

    @api.depends('vol_1j', 'seuil_faible', 'seuil_eleve')
    def _compute_regime(self):
        for rec in self:
            if not rec.vol_1j or not rec.seuil_eleve:
                rec.regime = False
            elif rec.vol_1j < rec.seuil_faible:
                rec.regime = 'faible'
            elif rec.vol_1j > rec.seuil_eleve:
                rec.regime = 'eleve'
            else:
                rec.regime = 'modere'

    def _compute_gauge_max(self):
        for rec in self:
            rec.gauge_max = 100.0

    @api.depends('vol_1j', 'vol_lstm_1j')
    def _compute_ecart(self):
        for rec in self:
            if rec.vol_lstm_1j:
                rec.ecart_garch_lstm = rec.vol_lstm_1j - rec.vol_1j
            else:
                rec.ecart_garch_lstm = 0.0

    @api.depends('rmse_garch', 'rmse_lstm')
    def _compute_meilleur_modele(self):
        for rec in self:
            if not rec.rmse_garch or not rec.rmse_lstm:
                rec.meilleur_modele = False
            else:
                rec.meilleur_modele = (
                    'lstm' if rec.rmse_lstm < rec.rmse_garch else 'garch'
                )

    @api.depends('rang_percentile', 'regime')
    def _compute_jauge_html(self):
        libelles = dict(self._fields['regime'].selection)
        for rec in self:
            if not rec.regime:
                rec.jauge_html = False
                continue
            pos = max(0.0, min(100.0, rec.rang_percentile))
            rec.jauge_html = (
                "<div style='position:relative;display:flex;width:100%;"
                "max-width:420px;height:22px;'>"
                "<div style='width:25%;background:#28a745'></div>"
                "<div style='width:50%;background:#ffc107'></div>"
                "<div style='width:25%;background:#dc3545'></div>"
                f"<div style='position:absolute;left:{pos:.1f}%;top:-3px;"
                "width:3px;height:28px;background:#000'></div>"
                "</div>"
                f"<div class='text-muted small mt-1'>Percentile {pos:.0f} % "
                f"- régime {libelles[rec.regime]}</div>"
            )

    # ------------------------------------------------------------------
    # Contraintes
    # ------------------------------------------------------------------
    @api.constrains('fenetre')
    def _check_fenetre(self):
        for rec in self:
            if rec.fenetre < 0 or (0 < rec.fenetre < 250):
                raise ValidationError(
                    _('La fenêtre doit valoir 0 (tout) ou au moins 250 séances.')
                )

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def action_recuperer_donnees(self):
        if estimer is None:
            raise UserError(
                _('Le module quant est introuvable : vérifiez les montages '
                  'Docker (./src) et la librairie arch.')
            )
        for rec in self:
            try:
                df = preparer_rendements(rec.fichier_csv, rec.fenetre)
                if len(df) < 250:
                    raise UserError(
                        _('Historique insuffisant : %s séances (minimum 250).')
                        % len(df)
                    )
                out = estimer(df, dist=rec.distribution)
            except UserError:
                raise
            except FileNotFoundError:
                raise UserError(
                    _('Fichier introuvable : %s') % rec.fichier_csv
                )
            except Exception as exc:
                _logger.exception("Echec de l'estimation GARCH")
                raise UserError(_("Échec de l'estimation : %s") % exc)
            rec._appliquer_resultats(out)
        return True

    def _appliquer_resultats(self, out):
        self.ensure_one()
        lignes = [Command.clear()]
        for d, v in zip(out['hist_dates'], out['hist_vol']):
            lignes.append(Command.create({
                'date': d, 'type': 'historique', 'volatilite': v,
            }))
        for d, v in zip(out['prev_dates'], out['prev_vol']):
            lignes.append(Command.create({
                'date': d, 'type': 'prevision', 'volatilite': v,
            }))
        vals = {k: out[k] for k in (
            'mu', 'omega', 'alpha', 'beta', 'nu', 'vol_1j', 'vol_5j',
            'vol_10j', 'seuil_faible', 'seuil_eleve', 'rang_percentile',
            'nb_observations', 'date_debut', 'date_fin',
        )}
        vals.update({
            'date_estimation': fields.Datetime.now(),
            'state': 'estime',
            'ligne_ids': lignes,
        })
        self.write(vals)

    def action_voir_graphique(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Volatilité conditionnelle et prévision',
            'res_model': 'cours.masi_vol.ligne',
            'view_mode': 'graph,tree',
            'domain': [('masi_vol_id', '=', self.id)],
        }

    # ------------------------------------------------------------------
    # Actions S5 : LSTM et comparaison
    # ------------------------------------------------------------------
    def _verifier_modele_lstm(self):
        if prevoir_vol_lendemain is None or preparer_rendements is None:
            raise UserError(_('Module quant introuvable : vérifiez le montage '
                              'Docker de ./src.'))
        for chemin in (CHEMIN_MODELE, CHEMIN_META):
            if not os.path.exists(chemin):
                raise UserError(_('Fichier du modèle introuvable : %s. Vérifiez '
                                  'le montage ./modeles et que le modèle est '
                                  'commité.') % chemin)

    def action_estimer_lstm(self):
        """Bouton : volatilité du lendemain prévue par le LSTM (inférence seule)."""
        self._verifier_modele_lstm()
        for rec in self:
            try:
                df = preparer_rendements(rec.fichier_csv, 0)
                debut = time.perf_counter()
                vol = prevoir_vol_lendemain(df['ret'].values, CHEMIN_MODELE,
                                            CHEMIN_META)
                duree_ms = (time.perf_counter() - debut) * 1000.0
            except UserError:
                raise
            except FileNotFoundError:
                raise UserError(_('Fichier introuvable : %s') % rec.fichier_csv)
            except ValueError as exc:
                raise UserError(_('Historique insuffisant : %s') % exc)
            except ImportError as exc:
                raise UserError(_('TensorFlow est introuvable dans le conteneur '
                                  'Odoo : %s') % exc)
            except Exception as exc:
                _logger.exception('Echec de la prevision LSTM')
                raise UserError(_('Échec de la prévision LSTM : %s') % exc)
            rec.write({'vol_lstm_1j': vol, 'temps_lstm_ms': duree_ms,
                       'date_lstm': fields.Datetime.now()})
        return True

    def action_estimer_tout(self):
        """Bouton unique pour la démonstration : GARCH puis LSTM."""
        self.action_recuperer_donnees()
        self.action_estimer_lstm()
        return True

    def action_charger_comparaison(self):
        """Bouton : charge les métriques du jeu de test (calculées au notebook 05)."""
        if lire_comparaison is None:
            raise UserError(_('Module quant introuvable.'))
        if not os.path.exists(CHEMIN_COMPARAISON):
            raise UserError(_('Fichier introuvable : %s. Exécutez le notebook 05 '
                              'et vérifiez le montage ./data.') % CHEMIN_COMPARAISON)
        try:
            res = lire_comparaison(CHEMIN_COMPARAISON)
            garch, lstm = res['prev_garch'], res['prev_lstm']
        except (ValueError, KeyError) as exc:
            raise UserError(_('Fichier de comparaison invalide : %s') % exc)
        self.write({
            'rmse_garch': garch['RMSE'], 'rmse_lstm': lstm['RMSE'],
            'mae_garch': garch['MAE'], 'mae_lstm': lstm['MAE'],
            'qlike_garch': garch['QLIKE'], 'qlike_lstm': lstm['QLIKE']})
        return True