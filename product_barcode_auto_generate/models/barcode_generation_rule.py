# -*- coding: utf-8 -*-
import logging

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError

from . import barcode_standards as bs

_logger = logging.getLogger(__name__)


class BarcodeGenerationRule(models.Model):
    _name = "barcode.generation.rule"
    _description = "Barcode Generation Rule"
    _order = "priority asc, id asc"

    name = fields.Char(required=True, translate=True)
    active = fields.Boolean(default=True)
    priority = fields.Integer(
        default=100,
        help="Lower value = higher priority when several rules are equally "
             "specific. Specificity (number of matched conditions) is "
             "considered first, then this priority.",
    )

    standard = fields.Selection(
        selection=[
            ("ean13", "EAN-13"),
            ("ean8", "EAN-8"),
            ("upca", "UPC-A"),
            ("custom", "Custom Template"),
        ],
        required=True,
        default="ean13",
    )

    prefix = fields.Char(
        help="Fixed leading digits: 200 for internal use, or your GS1 "
             "company prefix. For standard encodings the "
             "prefix plus the counter must fit the body length "
             "(total length minus the check digit).",
    )

    sequence_id = fields.Many2one(
        "ir.sequence",
        string="Counter Sequence",
        help="Each rule uses its own sequence. Created automatically if left "
             "empty when the rule is saved.",
        ondelete="restrict",
    )
    counter_padding = fields.Integer(
        string="Counter Length",
        default=5,
        help="Number of digits reserved for the counter (zero-padded).",
    )

    # --- Custom standard ---
    custom_template = fields.Char(
        string="Custom Template",
        help="Template for the 'Custom' standard. Placeholders: "
             "{prefix}, {seq} (zero-padded counter), {categ} (category id). "
             "No check digit is added for custom templates.",
    )

    # --- Applicability (combinable conditions) ---
    # Each condition is OPTIONAL. A rule matches a product only if ALL the
    # conditions that are set match. An empty condition means "any".
    # A rule with NO conditions is the global fallback.
    category_ids = fields.Many2many(
        "product.category",
        string="Product Categories",
        help="Optional. If set, the rule applies to these categories and "
             "their children. Leave empty to match any category.",
    )
    product_type = fields.Selection(
        selection=[
            ("consu", "Goods"),
            ("service", "Service"),
            ("combo", "Combo"),
        ],
        string="Product Type",
        help="Optional. If set, the rule applies only to this product type. "
             "Leave empty to match any type.",
    )
    is_global_fallback = fields.Boolean(
        string="Global Fallback",
        compute="_compute_is_global_fallback",
        store=True,
        help="True when no condition is set: the rule is the global default.",
    )

    # --- Existing barcode behaviour ---
    on_existing_barcode = fields.Selection(
        selection=[
            ("skip", "Skip (keep existing)"),
            ("overwrite", "Overwrite"),
        ],
        string="If Barcode Exists",
        required=True,
        default="skip",
    )

    # --- UI helpers ---
    rule_count_info = fields.Char(
        string="Next Number",
        compute="_compute_rule_count_info",
    )
    standard_help = fields.Html(
        string="Standard Info",
        compute="_compute_standard_help",
        sanitize=False,
    )

    # ------------------------------------------------------------------
    # Compute
    # ------------------------------------------------------------------
    @api.depends("category_ids", "product_type")
    def _compute_is_global_fallback(self):
        for rule in self:
            rule.is_global_fallback = not rule.category_ids and not rule.product_type

    def _compute_rule_count_info(self):
        for rule in self:
            if rule.sequence_id:
                rule.rule_count_info = str(rule.sequence_id.number_next_actual)
            else:
                rule.rule_count_info = _("(sequence not created yet)")

    @api.depends("standard", "prefix", "counter_padding", "custom_template")
    def _compute_standard_help(self):
        for rule in self:
            rule.standard_help = rule._build_standard_help_html()

    def _build_standard_help_html(self):
        """Return an HTML snippet describing the selected standard + a live example."""
        self.ensure_one()
        standard = self.standard
        prefix = self.prefix or ""
        pad = self.counter_padding or 0

        if standard == "custom":
            example = (self.custom_template or "{prefix}{seq}").format(
                prefix=prefix or "ABC", seq="1".zfill(pad or 5), categ="7"
            )
            return (
                "<div class='text-muted'>"
                "<b>Custom template</b> — free format, no check digit is added.<br/>"
                "Placeholders: <code>{prefix}</code>, <code>{seq}</code> "
                "(zero-padded counter), <code>{categ}</code> (category id).<br/>"
                "Example output: <code>%s</code>"
                "</div>" % example
            )

        total = bs.STANDARD_LENGTHS.get(standard)
        body = bs.body_length(standard)
        # Build a live example using prefix + a sample counter.
        sample_counter = "1".zfill(pad) if pad else ""
        sample_body = (prefix + sample_counter)[:body].ljust(body, "0")
        try:
            check = bs.compute_check_digit(standard, sample_body)
            example = sample_body + check
        except Exception:
            example = "(set a valid prefix and counter length)"

        names = {"ean13": "EAN-13", "ean8": "EAN-8", "upca": "UPC-A"}
        return (
            "<div class='text-muted'>"
            "<b>%s</b> — %d digits total = %d body digits "
            "(prefix + counter) + 1 check digit.<br/>"
            "The check digit is computed automatically (GS1 modulo-10).<br/>"
            "Structure: <code>[prefix %d][counter %d][check 1]</code><br/>"
            "Example: <code>%s</code>"
            "</div>" % (names[standard], total, body, len(prefix), pad, example)
        )

    # ------------------------------------------------------------------
    # Constraints
    # ------------------------------------------------------------------
    @api.constrains("standard", "prefix", "counter_padding", "custom_template")
    def _check_capacity(self):
        for rule in self:
            if rule.standard == "custom":
                if not rule.custom_template:
                    raise ValidationError(
                        _("Rule '%s': a custom template is required for the "
                          "Custom standard.") % rule.name
                    )
                continue
            prefix = rule.prefix or ""
            if prefix and not prefix.isdigit():
                raise ValidationError(
                    _("Rule '%s': prefix must contain digits only.") % rule.name
                )
            body_len = bs.body_length(rule.standard)
            if len(prefix) + rule.counter_padding != body_len:
                raise ValidationError(
                    _("Rule '%s' (%s): prefix length (%d) + counter length (%d) "
                      "must equal %d (the body length before the check digit).")
                    % (rule.name, rule.standard, len(prefix),
                       rule.counter_padding, body_len)
                )

    # ------------------------------------------------------------------
    # Sequence auto-creation
    # ------------------------------------------------------------------
    def _ensure_sequence(self):
        Sequence = self.env["ir.sequence"]
        for rule in self:
            if not rule.sequence_id:
                seq = Sequence.create({
                    "name": _("Barcode Rule: %s") % rule.name,
                    "code": "barcode.generation.rule.%s" % rule.id,
                    "implementation": "standard",
                    "padding": rule.counter_padding,
                    "number_increment": 1,
                    "number_next": 1,
                })
                rule.sequence_id = seq.id

    @api.model_create_multi
    def create(self, vals_list):
        rules = super().create(vals_list)
        rules._ensure_sequence()
        return rules

    # ------------------------------------------------------------------
    # Generation engine
    # ------------------------------------------------------------------
    def _next_counter(self):
        self.ensure_one()
        self._ensure_sequence()
        raw = self.env["ir.sequence"].next_by_code(self.sequence_id.code)
        if raw is None:
            raise UserError(
                _("Rule '%s': could not obtain the next number from its "
                  "sequence. Please check the rule's Counter Sequence.")
                % self.name
            )
        return str(raw).zfill(self.counter_padding)

    # Numbers already taken (typed by hand, imported) are skipped; past this
    # many in a row the rule is most likely misconfigured.
    MAX_SKIPPED = 1000

    def generate_barcode(self, product=None):
        """Next free barcode of the rule: a number already used by a product
        or a packaging is skipped, so a duplicate never blocks product
        creation."""
        self.ensure_one()
        for _attempt in range(self.MAX_SKIPPED):
            barcode = self._build_barcode(product)
            if not self._barcode_in_use(barcode):
                return barcode
        raise UserError(
            _("Rule '%(rule)s': the next %(count)s numbers are all used "
              "already. Check the rule's prefix and counter.",
              rule=self.name, count=self.MAX_SKIPPED)
        )

    def _barcode_in_use(self, barcode):
        products = self.env["product.product"].sudo().with_context(active_test=False)
        if products.search_count([("barcode", "=", barcode)], limit=1):
            return True
        # 18.0: packaging barcodes live on product.packaging (product.uom is 19.0+)
        return bool(self.env["product.packaging"].sudo().search_count(
            [("barcode", "=", barcode)], limit=1))

    def _build_barcode(self, product=None):
        self.ensure_one()
        counter = self._next_counter()

        if self.standard == "custom":
            categ_id = product.categ_id.id if product and product.categ_id else ""
            return (self.custom_template or "").format(
                prefix=self.prefix or "",
                seq=counter,
                categ=categ_id,
            )

        body = (self.prefix or "") + counter
        expected = bs.body_length(self.standard)
        if len(body) != expected:
            raise UserError(
                _("Rule '%s': generated body '%s' has %d digits, expected %d. "
                  "Check the prefix and counter length, or the counter may be "
                  "exhausted.") % (self.name, body, len(body), expected)
            )
        return body + bs.compute_check_digit(self.standard, body)

    # ------------------------------------------------------------------
    # Rule resolution for a product (combinable conditions)
    # ------------------------------------------------------------------
    def _matches_product(self, product):
        """Return (matched, specificity) for this rule against a product.

        A rule matches only if ALL its set conditions match. Specificity is the
        number of conditions that are set (higher = more specific).
        """
        self.ensure_one()
        specificity = 0

        if self.product_type:
            specificity += 1
            if product.type != self.product_type:
                return (False, 0)

        if self.category_ids:
            specificity += 1
            # Match if the product's category or any ancestor is in the set.
            categ = product.categ_id
            found = False
            while categ:
                if categ in self.category_ids:
                    found = True
                    break
                categ = categ.parent_id
            if not found:
                return (False, 0)

        return (True, specificity)

    @api.model
    def _resolve_for_product(self, product):
        """Return the best-matching rule for a product, or empty recordset.

        Resolution order:
          1. Manual rule set on the product always wins.
          2. Otherwise, among matching rules, pick the most specific
             (most matched conditions); ties broken by priority then id.
        """
        if product.barcode_rule_id:
            return product.barcode_rule_id

        rules = self.search([("active", "=", True)])
        best = self.browse()
        best_specificity = -1
        for rule in rules:
            matched, specificity = rule._matches_product(product)
            if not matched:
                continue
            # rules are pre-ordered by (priority asc, id asc); among equal
            # specificity the first encountered wins, so only replace on a
            # strictly higher specificity.
            if specificity > best_specificity:
                best = rule
                best_specificity = specificity
        return best
