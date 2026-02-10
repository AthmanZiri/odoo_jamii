from odoo import http
from odoo.http import request
import json
import logging

_logger = logging.getLogger(__name__)

class JamiiPaymentController(http.Controller):

    @http.route('/jamii/payment/callback', type='jsonrpc', auth='public', methods=['POST'], csrf=False)
    def payment_callback(self, **kwargs):
        """
        Endpoint to receive payment notifications (Webhooks).
        Expected JSON structure (Example):
        {
            "transaction_reference": "MPS12345",
            "provider_reference": "KCB123",
            "amount": 500,
            "phone_number": "254712345678",
            "payer_name": "John Doe"
        }
        """
        try:
            data = json.loads(request.httprequest.data)
            _logger.info(f"Jamii Payment Callback received: {data}")
            
            ref = data.get('transaction_reference')
            amount = data.get('amount')
            phone = data.get('phone_number')
            
            if not ref or not amount:
                return {'status': 'error', 'message': 'Missing reference or amount'}

            # Check if transaction exists
            existing = request.env['jamii.payment.transaction'].sudo().search([('transaction_reference', '=', ref)], limit=1)
            if existing:
                return {'status': 'ok', 'message': 'Transaction already exists'}

            # Create Transaction
            transaction = request.env['jamii.payment.transaction'].sudo().create({
                'transaction_reference': ref,
                'provider_reference': data.get('provider_reference'),
                'amount': float(amount),
                'phone_number': phone,
                'payer_name': data.get('payer_name'),
                'payload': json.dumps(data),
            })
            
            # Trigger Process
            transaction.process_transaction()
            
            return {'status': 'ok', 'transaction_id': transaction.id}
            
        except Exception as e:
            _logger.error(f"Jamii Payment Callback Error: {e}")
            return {'status': 'error', 'message': str(e)}
