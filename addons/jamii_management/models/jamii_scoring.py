from odoo import models, fields

class JamiiScoreCriteria(models.Model):
    _name = 'jamii.score.criteria'
    _description = 'Scoring Criteria'

    name = fields.Char(string='Criteria Name', required=True, help="e.g., Wall Material, Roofing")
    name_sw = fields.Char(string='Swahili Name')
    description = fields.Text(string='Description')
    description_sw = fields.Text(string='Swahili Description')
    category = fields.Selection([
        ('housing', 'Housing & Infrastructure'),
        ('assets', 'Asset Wealth Index'),
        ('resilience', 'Socio-Economic Resilience'),
    ], string='Category', required=True)
    option_ids = fields.One2many('jamii.score.option', 'criteria_id', string='Options')

class JamiiScoreOption(models.Model):
    _name = 'jamii.score.option'
    _description = 'Scoring Option'
    _order = 'score desc'

    criteria_id = fields.Many2one('jamii.score.criteria', string='Criteria', required=True, ondelete='cascade')
    name = fields.Char(string='Option Name', required=True, help="e.g., Coral Stone, Mud")
    name_sw = fields.Char(string='Swahili Name')
    score = fields.Integer(string='Score', required=True, help="Points assigned for this option")

class JamiiScoreMatrix(models.Model):
    _name = 'jamii.score.matrix'
    _description = 'Scoring Matrix Thresholds'
    _order = 'min_score'

    name = fields.Char(string='Category Name', required=True, help="e.g., Vulnerable, Middle Income")
    min_score = fields.Integer(string='Min Score', required=True)
    max_score = fields.Integer(string='Max Score', required=True)
    grouping_category = fields.Selection([
        ('vulnerable', 'Vulnerable'),
        ('middle', 'Middle Income'),
        ('founding', 'Founding Families'),
        ('institution', 'Institution'),
    ], string='Grouping Category', required=True)
    target_amount = fields.Monetary(string='Contribution Target', currency_id='currency_id')
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id)
