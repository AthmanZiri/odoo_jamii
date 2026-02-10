from odoo import models, fields, api

class JamiiHousehold(models.Model):
    _name = 'jamii.household'
    _description = 'Jamii Household'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Household Name', required=True, tracking=True)
    member_id = fields.Char(string='Jamii Member ID', required=True, copy=False, readonly=True, default=lambda self: 'New')
    head_partner_id = fields.Many2one('res.partner', string='Household Head', required=True, tracking=True)
    
    location_id = fields.Many2one('jamii.location', string='Location', tracking=True)
    plot_number = fields.Char(string='Plot Number')
    
    # Household Composition
    member_ids = fields.One2many('res.partner', 'jamii_household_id', string='Household Members')
    dependents_count = fields.Integer(string='Number of Dependents', compute='_compute_dependents', store=True)

    # Scoring & Categorization
    grouping_category = fields.Selection([
        ('vulnerable', 'Vulnerable'),
        ('middle', 'Middle Income'),
        ('founding', 'Founding Families'),
        ('institution', 'Institution'),
    ], string='Grouping Category', tracking=True, compute='_compute_grouping_category', store=True, readonly=False)
    
    total_score = fields.Integer(string='Assessment Score', tracking=True)
    
    # Financials (Computed from Accounting)
    contribution_target = fields.Monetary(string='Total Contribution Goal', currency_field='currency_id')
    total_contributed = fields.Monetary(string='Total Contributed', compute='_compute_financials')
    balance = fields.Monetary(string='Remaining Balance', compute='_compute_financials')
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id)
    
    latitude = fields.Char(string='Latitude', help="Deprecated: use property_ids")
    longitude = fields.Char(string='Longitude', help="Deprecated: use property_ids")

    property_ids = fields.One2many('jamii.household.property', 'household_id', string='Property Locations')
    
    account_move_ids = fields.One2many('account.move', 'jamii_household_id', string='Contributions/Invoices')
    payment_ids = fields.One2many('account.payment', 'jamii_household_id', string='Payments')
    
    contribution_count = fields.Integer(string='Contribution Count', compute='_compute_contribution_count')
    
    score_line_ids = fields.One2many('jamii.household.score', 'household_id', string='Score Lines')
    
    state = fields.Selection([
        ('draft', 'Draft/Pending Registration'),
        ('registered', 'Registered'),
        ('categorized', 'Categorized'),
        ('closed', 'Closed')
    ], string='Status', default='draft')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('member_id', 'New') == 'New':
                vals['member_id'] = self.env['ir.sequence'].next_by_code('jamii.household') or 'New'
        return super(JamiiHousehold, self).create(vals_list)

    @api.depends('member_ids')
    def _compute_dependents(self):
        for record in self:
            record.dependents_count = len(record.member_ids)

    @api.depends('total_score')
    def _compute_grouping_category(self):
        for record in self:
            if record.total_score:
                # Find matching matrix
                matrix = self.env['jamii.score.matrix'].search([
                    ('min_score', '<=', record.total_score),
                    ('max_score', '>=', record.total_score)
                ], limit=1)
                if matrix:
                    record.grouping_category = matrix.grouping_category
                    # Auto-set target from matrix
                    record.contribution_target = matrix.target_amount

    @api.depends('payment_ids.amount', 'payment_ids.state')

    @api.depends('payment_ids.amount', 'payment_ids.state')
    def _compute_financials(self):
        for record in self:
            # Sum posted payments
            record.total_contributed = sum(record.payment_ids.filtered(lambda p: p.state == 'posted').mapped('amount'))
            record.balance = record.contribution_target - record.total_contributed

    @api.depends('payment_ids.amount', 'payment_ids.state')
    def _compute_contribution_count(self):
        for record in self:
            record.contribution_count = len(record.payment_ids)

    def action_view_contributions(self):
        self.ensure_one()
        return {
            'name': 'Payments',
            'type': 'ir.actions.act_window',
            'view_mode': 'list,form',
            'res_model': 'account.payment',
            'domain': [('jamii_household_id', '=', self.id)],
            'context': {'default_jamii_household_id': self.id},
        }
        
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

    def action_create_registration_invoice(self):
        self.ensure_one()
        # Find or create Registration product
        product = self.env['product.product'].search([('name', '=', 'Jamii Registration Fee')], limit=1)
        
        # Get registration fee from settings
        reg_fee = float(self.env['ir.config_parameter'].sudo().get_param('jamii_management.registration_fee', 0.0))
        
        if not product:
            product = self.env['product.product'].create({
                'name': 'Jamii Registration Fee',
                'type': 'service',
                'list_price': reg_fee,
            })
        
        invoice = self.env['account.move'].create({
            'move_type': 'out_invoice',
            'partner_id': self.head_partner_id.id,
            'jamii_household_id': self.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': product.id,
                'name': 'Registration Fee',
                'quantity': 1,
                'price_unit': reg_fee,
            })]
        })
        invoice.action_post()
        return invoice

    def action_create_contribution_invoice(self):
        self.ensure_one()
        if not self.grouping_category:
            return
        
        product = self.env['product.product'].search([('name', '=', 'Jamii Contribution')], limit=1)
        if not product:
            product = self.env['product.product'].create({
                'name': 'Jamii Contribution',
                'type': 'service',
            })

        invoice = self.env['account.move'].create({
            'move_type': 'out_invoice',
            'partner_id': self.head_partner_id.id,
            'jamii_household_id': self.id,
            'invoice_line_ids': [(0, 0, {
                'product_id': product.id,
                'name': f'Contribution Target ({self.grouping_category})',
                'quantity': 1,
                'price_unit': self.contribution_target,
            })]
        })
        invoice.action_post()
        self.state = 'categorized'
        return invoice


class JamiiHouseholdProperty(models.Model):
    _name = 'jamii.household.property'
    _description = 'Jamii Household Property'

    name = fields.Char(string='Property Name', default='Home')
    latitude = fields.Char(string='Latitude', required=True)
    longitude = fields.Char(string='Longitude', required=True)
    household_id = fields.Many2one('jamii.household', string='Household', ondelete='cascade')

class AccountMove(models.Model):
    _inherit = 'account.move'

    jamii_household_id = fields.Many2one('jamii.household', string='Jamii Household')

    def action_post(self):
        res = super(AccountMove, self).action_post()
        for move in self:
            if move.jamii_household_id and move.state == 'posted' and move.payment_state in ('paid', 'in_payment'):
                move._update_jamii_status()
        return res

    def _update_jamii_status(self):
        if self.jamii_household_id.state == 'draft':
            self.jamii_household_id.state = 'registered'
            # Now that it's registered, trigger categorization invoice if category exists
            if self.jamii_household_id.grouping_category:
                self.jamii_household_id.action_create_contribution_invoice()

class JamiiHouseholdScore(models.Model):
    _name = 'jamii.household.score'
    _description = 'Household Assessment Score'

    household_id = fields.Many2one('jamii.household', string='Household', ondelete='cascade')
    criteria_id = fields.Many2one('jamii.score.criteria', string='Criteria', required=True)
    option_id = fields.Many2one('jamii.score.option', string='Selected Option', required=True)
    score = fields.Integer(related='option_id.score', store=True)

class AccountPayment(models.Model):
    _inherit = 'account.payment'

    jamii_household_id = fields.Many2one('jamii.household', string='Jamii Household')
    jamii_transaction_id = fields.Many2one('jamii.payment.transaction', string='Jamii API Transaction')
