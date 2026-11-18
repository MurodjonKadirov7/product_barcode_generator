# -*- coding: utf-8 -*-
from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    # A company field, not an ir.config_parameter: unticking a boolean
    # parameter deletes it, which a "default on" parameter reads back as on.
    barcode_auto_generate = fields.Boolean(
        string="Auto-generate barcodes on product creation",
        default=True,
    )


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    barcode_auto_generate = fields.Boolean(
        related="company_id.barcode_auto_generate",
        readonly=False,
    )
