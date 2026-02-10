from odoo import models, fields

class JamiiLocation(models.Model):
    _name = 'jamii.location'
    _description = 'Jamii Location'
    _order = 'name'

    name = fields.Char(string='Location Name', required=True)
    code = fields.Char(string='Location Code')
    description = fields.Text(string='Description')
