from odoo import models, fields

class ResPartner(models.Model):
    _inherit = 'res.partner'

    jamii_household_id = fields.Many2one('jamii.household', string='Jamii Household')
    is_household_head = fields.Boolean(string='Is Household Head')
    id_number = fields.Char(string='ID Number')

    def action_view_members(self):
        self.ensure_one()
        return {
            'name': 'Members',
            'type': 'ir.actions.act_window',
            'view_mode': 'list,form',
            'res_model': 'res.partner',
            'domain': [('jamii_household_id', '=', self.id)],
            'context': {'default_jamii_household_id': self.id},
        }

    def action_view_partner_invoices(self):
        self.ensure_one()
        return {
            'name': 'Household Invoices',
            'type': 'ir.actions.act_window',
            'view_mode': 'list,form',
            'res_model': 'account.move',
            'domain': [('jamii_household_id', '=', self.jamii_household_id.id)],
            'context': {'default_jamii_household_id': self.jamii_household_id.id},
        }
