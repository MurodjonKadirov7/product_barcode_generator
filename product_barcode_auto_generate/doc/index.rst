=========================
Product Barcode Generator
=========================

Gives every new product and variant a valid barcode, check digit included.

Standards
=========

EAN-13
    13 digits: prefix + counter (12) + check digit.
EAN-8
    8 digits: prefix + counter (7) + check digit.
UPC-A
    12 digits: prefix + counter (11) + check digit.
Custom template
    Free format with ``{prefix}``, ``{seq}`` (the counter) and ``{categ}``
    (category id). No check digit.

The check digit of EAN-13, EAN-8 and UPC-A is computed with the GS1
modulo-10 algorithm.

Rules
=====

*Inventory > Configuration > Barcode Generation Rules*. A rule has:

* a standard, a prefix and a counter length (prefix + counter must fill the
  digits before the check digit), with its own counter;
* optional conditions: product categories (sub-categories included) and a
  product type. A rule without conditions is the global default;
* what to do when the product already has a barcode: keep it or overwrite it.

The rule set on a product (field *Barcode Rule*) always wins. Otherwise the
matching rule with the most conditions is used; between equal ones, the
priority (drag the rules in the list).

The module installs the rule *Internal EAN-13 (200)*: GS1 reserves the
prefixes 20 to 29 for internal use. For products sold through other shops,
put your own GS1 company prefix.

Generating
==========

* Automatically when a product or a variant is created. Switch it off per
  company in *Inventory > Configuration > Settings*, block *Barcode
  Generation*.
* With the *Generate* button next to the barcode field on a product or a
  variant.
* With *Actions > Generate Barcodes* on the products or variants list, for
  many at once; for a product, every variant is numbered.

A number already used by a product or a packaging is skipped, so generation
never creates a duplicate.

Access
======

Rules are managed by administrators. Anyone who can edit a product can
generate its barcode.

Requirements
============

* Odoo 20, Community or Enterprise.
* Depends on ``product`` and ``stock``.
