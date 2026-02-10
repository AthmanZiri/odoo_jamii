from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)

class JamiiPaymentTransaction(models.Model):
    _name = 'jamii.payment.transaction'
    _description = 'Jamii Payment Transaction'
    _order = 'date desc'

    transaction_reference = fields.Char(string='Transaction Ref', required=True, copy=False)
    provider_reference = fields.Char(string='Provider Ref')
    amount = fields.Monetary(string='Amount', required=True, currency_field='currency_id')
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id)
    
    payer_name = fields.Char(string='Payer Name')
    phone_number = fields.Char(string='Phone Number')
    date = fields.Datetime(string='Date', default=fields.Datetime.now)
    
    status = fields.Selection([
        ('draft', 'Draft'),
        ('posted', 'Posted'),
        ('error', 'Error')
    ], string='Status', default='draft')
    
    status_message = fields.Text(string='Status Message')
    payload = fields.Text(string='Raw Payload')
    
    jamii_household_id = fields.Many2one('jamii.household', string='Matched Household')
    account_payment_id = fields.Many2one('account.payment', string='Odoo Payment')

    def process_transaction(self):
        """
        Matches the transaction to a household and creates an accounting payment.
        """
        self.ensure_one()
        try:
            # 1. match household by phone number in members
            # sanitize phone number (basic)
            phone = self.phone_number.strip() if self.phone_number else ''
            
            # Simple search on partners
            partner = self.env['res.partner'].search([
                '|', ('phone', 'ilike', phone), ('mobile', 'ilike', phone)
            ], limit=1)
            
            household = False
            if partner:
                if partner.jamii_household_id:
                    household = partner.jamii_household_id
                # Check if partner is a head of household directly
                household_head = self.env['jamii.household'].search([('head_partner_id', '=', partner.id)], limit=1)
                if household_head:
                    household = household_head

            if household:
                self.jamii_household_id = household
                
                # 2. Create Payment
                # Find a journal - preferably one named 'M-Pesa' or 'Bank'
                journal = self.env['account.journal'].search([('type', 'in', ('bank', 'cash'))], limit=1)
                if not journal:
                    raise ValueError("No suitable Bank/Cash journal found.")
                
                payment_method = self.env.ref('account.account_payment_method_manual_in')
                
                payment_vals = {
                    'payment_type': 'inbound',
                    'partner_type': 'customer',
                    'partner_id': partner.id,
                    'amount': self.amount,
                    'currency_id': self.currency_id.id,
                    'journal_id': journal.id,
                    'payment_method_line_id': payment_method.id if payment_method else False,
                    'ref': self.transaction_reference,
                    'date': self.date.date(),
                    'jamii_household_id': household.id,
                    'jamii_transaction_id': self.id,
                }
                
                payment = self.env['account.payment'].create(payment_vals)
                payment.action_post()
                
                self.account_payment_id = payment
                self.status = 'posted'
                self.status_message = "Payment created and posted successfully."
            else:
                self.status = 'error'
                self.status_message = f"Could not find a household member with phone {phone}"
                
        except Exception as e:
            self.status = 'error'
            self.status_message = str(e)
            _logger.error(f"Error processing Jamii transaction {self.transaction_reference}: {e}")
