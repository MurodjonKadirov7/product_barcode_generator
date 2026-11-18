# -*- coding: utf-8 -*-
from odoo.exceptions import ValidationError
from odoo.tests import TransactionCase, tagged

from ..models import barcode_standards as bs


@tagged('post_install', '-at_install')
class TestBarcodeGenerator(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Rule = cls.env['barcode.generation.rule']
        # Only the rules of the test count: the shipped default stays aside.
        cls.Rule.search([]).active = False
        cls.env.company.barcode_auto_generate = True
        cls.rule = cls.Rule.create({
            'name': 'Test EAN-13', 'standard': 'ean13',
            'prefix': '209', 'counter_padding': 9,
        })
        cls.categ = cls.env['product.category'].create({'name': 'Barcode test'})

    def _product(self, **vals):
        return self.env['product.template'].create(dict({'name': 'Barcode widget'}, **vals))

    def test_check_digits(self):
        self.assertEqual(bs.compute_check_digit('ean13', '400638133393'), '1')
        self.assertEqual(bs.compute_check_digit('ean8', '9638507'), '4')
        self.assertEqual(bs.compute_check_digit('upca', '03600029145'), '2')
        self.assertTrue(bs.is_valid('ean13', '2000000000015'))

    def test_generated_on_creation(self):
        product = self._product()
        self.assertTrue(product.barcode.startswith('209'))
        self.assertEqual(len(product.barcode), 13)
        self.assertTrue(bs.is_valid('ean13', product.barcode))

    def test_auto_generation_can_be_switched_off(self):
        settings = self.env['res.config.settings'].create({'barcode_auto_generate': False})
        settings.execute()
        self.assertFalse(self.env.company.barcode_auto_generate)
        self.assertFalse(self._product().barcode)

    def test_every_variant_gets_its_own_barcode(self):
        attribute = self.env['product.attribute'].create({
            'name': 'Size', 'value_ids': [(0, 0, {'name': 'S'}), (0, 0, {'name': 'M'})],
        })
        template = self._product(attribute_line_ids=[(0, 0, {
            'attribute_id': attribute.id, 'value_ids': [(6, 0, attribute.value_ids.ids)],
        })])
        barcodes = template.product_variant_ids.mapped('barcode')
        self.assertEqual(len(template.product_variant_ids), 2)
        self.assertTrue(all(barcodes))
        self.assertEqual(len(set(barcodes)), 2)

    def test_used_numbers_are_skipped(self):
        first = self._product()
        # Someone typed the next number by hand on another product.
        nxt = self.rule.sequence_id.number_next_actual
        body = '209' + str(nxt).zfill(9)
        taken = body + bs.compute_check_digit('ean13', body)
        self.env['product.template'].with_context(skip_barcode_generation=True).create(
            {'name': 'Typed by hand', 'barcode': taken})
        second = self._product()
        self.assertNotEqual(second.barcode, taken)
        self.assertNotEqual(second.barcode, first.barcode)
        self.assertTrue(bs.is_valid('ean13', second.barcode))

    def test_most_specific_rule_wins(self):
        special = self.Rule.create({
            'name': 'Category rule', 'standard': 'ean8', 'prefix': '29',
            'counter_padding': 5, 'category_ids': [(6, 0, self.categ.ids)],
        })
        product = self._product(categ_id=self.categ.id)
        self.assertEqual(self.Rule._resolve_for_product(product), special)
        self.assertEqual(len(product.barcode), 8)

    def test_existing_barcode_is_kept_by_default(self):
        product = self._product()
        before = product.barcode
        product.action_generate_barcode()
        self.assertEqual(product.barcode, before)

    def test_capacity_is_checked(self):
        with self.assertRaises(ValidationError):
            self.Rule.create({'name': 'Too long', 'standard': 'ean13',
                              'prefix': '2000', 'counter_padding': 9})
