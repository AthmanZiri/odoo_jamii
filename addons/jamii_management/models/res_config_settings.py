from odoo import models, fields

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    jamii_registration_fee = fields.Float(
        string="Registration Fee",
        config_parameter='jamii_management.registration_fee',
        default=100.0,
    )
