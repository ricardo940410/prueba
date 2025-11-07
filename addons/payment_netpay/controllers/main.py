# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
import logging

_logger = logging.getLogger(__name__)

class NetPayController(http.Controller):

    @http.route(['/payment/netpay/return'], type='http', auth='public', csrf=False, website=True, methods=['GET', 'POST'])
    def netpay_return(self, **kwargs):
        _logger.info('NetPay return payload (HTTP): %s', kwargs)
        return request.redirect('/payment/status')

    @http.route(['/payment/netpay/webhook'], type='json', auth='public', csrf=False, methods=['POST'])
    def netpay_webhook(self, **payload):
        headers = dict(request.httprequest.headers) if request.httprequest else {}
        _logger.info('NetPay webhook headers: %s', headers)
        _logger.info('NetPay webhook payload: %s', payload)
        return {'received': True}

    # Servicio de respuesta de la TPV Smart (debe devolver 20x y {"code":"00"})
    @http.route(['/payment/netpay/terminal/response'], type='json', auth='public', csrf=False, methods=['POST'])
    def netpay_terminal_response(self, **payload):
        try:
            headers = dict(request.httprequest.headers)
        except Exception:
            headers = {}
        _logger.info('NetPay TERMINAL response headers: %s', headers)
        _logger.info('NetPay TERMINAL response payload: %s', payload)
        # TODO: ubicar transacción por traceability / orderId y actualizar estado
        return {'code': '00', 'message': 'Recibido'}
