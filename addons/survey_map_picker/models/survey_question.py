from odoo import fields, models

class SurveyQuestion(models.Model):
    _inherit = 'survey.question'

    css_custom_class = fields.Char(string='Custom CSS Class', help="Custom CSS class to be added to the question wrapper in the frontend survey.")
