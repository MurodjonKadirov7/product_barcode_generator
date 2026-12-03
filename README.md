# Product Barcode Generator

An Odoo 20 module that gives every new product and variant a valid barcode:
EAN-13, EAN-8 or UPC-A with the GS1 check digit, or a custom template.

![Product Barcode Generator](product_barcode_auto_generate/static/description/banner.png)

## Features

- EAN-13, EAN-8, UPC-A with the check digit computed for you; custom template
  with `{prefix}`, `{seq}`, `{categ}`.
- Rules with a prefix, a counter of their own and optional conditions:
  category (sub-categories included), product type, or one global rule.
  The most specific rule wins; a rule can be forced on a product.
- Generated when a product or a variant is created; a switch per company.
- Generate button next to the barcode field and **Actions › Generate
  Barcodes** on product lists.
- Every variant gets its own barcode.
- Numbers already used by a product or a packaging are skipped.
- Default rule: EAN-13 with prefix 200 (GS1 range for internal use).
- Odoo 20 Community and Enterprise; depends on `product` and `stock`.
- Translations: English, Russian, Uzbek, German, Spanish, French, Italian,
  Portuguese (Brazil), Turkish, Polish, Arabic, Chinese (Simplified).

## Installation

Buy and download the module from Odoo Apps, then copy the
`product_barcode_auto_generate` folder into a directory on your `addons_path`,
for example:

```ini
addons_path = /opt/odoo/addons,/opt/odoo/custom-addons
```

Then restart Odoo, update the Apps list and install **Product Barcode
Generator (EAN-13, EAN-8, UPC-A)**.

On odoo.sh, commit the folder to your project repository.

## Usage

1. Optionally, in **Inventory › Configuration › Barcode Generation Rules**,
   set your GS1 company prefix or add rules per category.
2. Create products: barcodes appear by themselves.
3. For existing products, select them and use **Actions › Generate Barcodes**.

## License

GNU Lesser General Public License v3 (LGPL-3). See [LICENSE](LICENSE).

## Author

[todoo.uz](https://todoo.uz)
