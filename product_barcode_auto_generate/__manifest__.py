# Copyright todoo.uz. License OPL-1 (Odoo Proprietary License v1.0).
{
    "name": "Product Barcode Generator (EAN-13, EAN-8, UPC-A)",
    # 19.0.2.0.0: Odoo Apps edition. Barcodes on every variant, numbers in use
    #             skipped, auto-generation switch per company that can really
    #             be turned off, internal prefix 200 by default.
    "version": "19.0.2.0.0",
    "summary": "Valid EAN-13, EAN-8 and UPC-A barcodes for every product and "
               "variant, with check digits, rules by category or type and "
               "your own prefix",
    "description": """
Product Barcode Generator
=========================
Gives every new product and variant a valid barcode, check digit included.

* Standards: EAN-13, EAN-8, UPC-A (GS1 modulo-10 check digit), or a custom
  template with {prefix}, {seq} and {categ}.
* Rules (Inventory > Configuration > Barcode Generation Rules): a prefix, a
  counter of its own and conditions. The most specific rule wins: the rule set
  on the product, then category (and its parents) and product type, then the
  global default.
* Automatic on creation, for every variant, also variants added later; a
  switch per company in Inventory settings.
* Generate button next to the barcode field, and a Generate Barcodes action on
  product lists for many products at once.
* Numbers already used by a product or a packaging are skipped, so a
  duplicate never blocks creating a product.
* An existing barcode is kept, or overwritten if the rule says so.

The default rule uses the prefix 200: GS1 reserves 20-29 for internal use.
Put your own GS1 company prefix for products sold outside.
""",
    "category": "Inventory/Inventory",
    "author": "todoo.uz",
    "maintainer": "todoo.uz",
    "support": "info@todoo.uz",
    "website": "https://todoo.uz",
    "license": "OPL-1",
    "price": 7.0,
    "currency": "USD",
    "depends": ["product", "stock"],
    "data": [
        "security/ir.model.access.csv",
        "data/barcode_generation_rule_data.xml",
        "views/barcode_generation_rule_views.xml",
        "views/product_template_views.xml",
        "views/res_config_settings_views.xml",
        "views/menus.xml",
    ],
    "images": [
        "static/description/banner.png",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
    "assets": {
        "web.assets_backend": [
            "product_barcode_auto_generate/static/src/js/barcode_generate_field.js",
            "product_barcode_auto_generate/static/src/xml/barcode_generate_field.xml",
        ],
    },
}
