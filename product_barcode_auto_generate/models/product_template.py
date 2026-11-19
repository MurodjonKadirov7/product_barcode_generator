# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class ProductTemplate(models.Model):
    _inherit = "product.template"

    barcode_rule_id = fields.Many2one(
        "barcode.generation.rule",
        string="Barcode Rule",
        help="Optional. Force a specific barcode generation rule for this "
             "product and its variants. If empty, the matching rule is "
             "resolved automatically from category / type / global rules.",
    )

    # ------------------------------------------------------------------
    # Manual action: every variant of the selected products
    # ------------------------------------------------------------------
    def action_generate_barcode(self):
        """Generate barcodes for all variants of the selected products."""
        return self.product_variant_ids.action_generate_barcode()

    # ------------------------------------------------------------------
    # Prefix warning (UI only)
    # ------------------------------------------------------------------
    @api.onchange("barcode")
    def _onchange_barcode_rule_prefix(self):
        Rule = self.env["barcode.generation.rule"]
        for product in self:
            if not product.barcode:
                continue
            rule = Rule._resolve_for_product(product)
            if rule and rule.prefix and not product.barcode.startswith(rule.prefix):
                return {
                    "warning": {
                        "title": _("Non-standard barcode prefix"),
                        "message": _(
                            "The entered barcode does not start with the "
                            "prefix '%s' expected by rule '%s'. Make sure this "
                            "is intentional."
                        ) % (rule.prefix, rule.name),
                    }
                }
