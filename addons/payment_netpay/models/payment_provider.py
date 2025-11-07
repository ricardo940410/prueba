# -*- coding: utf-8 -*-
import json
import logging
import requests
from odoo import api, fields, models

_logger = logging.getLogger(__name__)

class PaymentProvider(models.Model):
    _inherit = 'payment.provider'

    code = fields.Selection(
        selection_add=[('netpay', 'NetPay')],
        ondelete={'netpay': 'set default'}
    )

    # Credenciales OAuth Smart API (NetPay)
    netpay_oauth_auth_string = fields.Char(string='OAuth Auth String (Basic)', groups='base.group_system')
    netpay_oauth_username = fields.Char(string='OAuth Username', groups='base.group_system')
    netpay_oauth_password = fields.Char(string='OAuth Password', groups='base.group_system')
    netpay_oauth_grant_type = fields.Char(string='OAuth grant_type', default='password', groups='base.group_system')

    # Múltiples terminales
    netpay_terminal_ids = fields.One2many('payment.provider.terminal', 'provider_id', string='NetPay Terminals')

    # Compatibilidad (Odoo 18 espera recordsets)
    def _get_supported_currencies(self):
        self.ensure_one()
        if self.code == 'netpay':
            return self.env['res.currency'].search([('name', 'in', ['MXN'])])
        return super()._get_supported_currencies()

    def _get_default_payment_method_types(self):
        self.ensure_one()
        if self.code == 'netpay':
            return ['card']
        return super()._get_default_payment_method_types()

    # Selección de terminal (por website -> default -> primera activa)
    def _netpay_pick_terminal(self, tx_values=None):
        self.ensure_one()
        tx_values = tx_values or {}
        website = tx_values.get('website') or self.env['website'].get_current_website()
        terminals = self.netpay_terminal_ids.filtered('active').sorted('sequence')
        if website:
            by_site = terminals.filtered(lambda t: t.website_id == website)
            if by_site:
                return by_site[0]
        default = terminals.filtered(lambda t: t.is_default)
        return default[0] if default else (terminals[0] if terminals else False)

    # OAuth Smart API (según docs NetPay)
    def _netpay_oauth_token(self, terminal=None, timeout=15):
        self.ensure_one()
        if self.code != 'netpay':
            return None
        auth_str = self.netpay_oauth_auth_string or ''
        username = self.netpay_oauth_username or ''
        password = self.netpay_oauth_password or ''
        grant_type = self.netpay_oauth_grant_type or 'password'
        if not (auth_str and username and password):
            _logger.error('NetPay OAuth: faltan credenciales en el provider.')
            return None
        base = (terminal.base_url if (terminal and terminal.base_url) else None)
        if not base:
            if terminal and terminal.env_mode == 'prod':
                base = 'https://suite.netpay.com.mx'
            else:
                base = 'http://nubeqa.netpay.com.mx:3334'
        url = f"{base}/oauth-service/oauth/token"
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
            'Authorization': f"Basic {auth_str}",
        }
        data = {
            'grant_type': grant_type,
            'username': username,
            'password': password,
        }
        try:
            resp = requests.post(url, headers=headers, data=data, timeout=timeout)
            resp.raise_for_status()
            payload = resp.json()
            return payload.get('access_token')
        except Exception as e:
            _logger.exception('NetPay OAuth error: %s', e)
            return None

    # Venta Smart API (tarjeta presente)
    def _netpay_terminal_sale(self, amount, tx_values=None, timeout=20):
        self.ensure_one()
        tx_values = tx_values or {}
        terminal = self._netpay_pick_terminal(tx_values)
        if not terminal:
            raise ValueError('No hay terminal NetPay configurada/activa para este provider.')
        token = self._netpay_oauth_token(terminal=terminal)
        if not token:
            raise ValueError('No se pudo obtener access_token de NetPay OAuth.')
        base = (terminal.base_url if terminal.base_url else
                ('https://suite.netpay.com.mx' if terminal.env_mode == 'prod'
                 else 'http://nubeqa.netpay.com.mx:3334'))
        url = f"{base}/netpay-integration-service/transactions/sale"
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f"Bearer {token}",
        }
        body = {
            'serialNumber': terminal.serial_number,
            'amount': str(amount),
            'storeId': terminal.store_id,
            'traceability': tx_values.get('traceability') or {},
        }
        try:
            resp = requests.post(url, headers=headers, data=json.dumps(body), timeout=timeout)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            _logger.exception('NetPay sale error: %s', e)
            raise

    def _netpay_prepare_charge_payload(self, tx_values):
        self.ensure_one()
        return {
            'amount': tx_values.get('amount'),
            'currency': tx_values.get('currency', 'MXN'),
            'reference': tx_values.get('reference'),
            'description': tx_values.get('reference'),
            'customer': {
                'email': tx_values.get('partner_email'),
                'name': tx_values.get('partner_name'),
            },
            'return_url': '/payment/netpay/return',
        }
