from odoo import fields, models

class CoursMasiVolLigne(models.Model):
    _name = 'cours.masi_vol.ligne'
    _description = 'Point de volatilite (historique ou prevision)'
    _order = 'date'

    masi_vol_id = fields.Many2one('cours.masi_vol', required=True,
                                  ondelete='cascade', index=True)
    date = fields.Date(required=True)
    type = fields.Selection([('historique', 'Historique'),
                             ('prevision', 'Prévision')], required=True)
    volatilite = fields.Float('Volatilité (%/jour)', digits=(16, 4),
                              group_operator='avg')