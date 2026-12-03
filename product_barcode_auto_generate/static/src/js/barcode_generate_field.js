/** @odoo-module **/

import { registry } from "@web/core/registry";
import { CharField, charField, charFieldProps } from "@web/views/fields/char/char_field";
import { useService } from "@web/core/utils/hooks";
import { t, useProps } from "@odoo/owl";

/**
 * Barcode field with an inline "Generate" button.
 *
 * Extends the standard CharField so the input stays 100% native: Studio can
 * move/relabel the field freely and the Generate button travels with it,
 * because the button is part of this widget's template (not a sibling node
 * glued in via XML xpath).
 *
 * The button:
 *  - is shown only when the field is empty and the user is allowed,
 *  - calls action_generate_barcode on the current record,
 *  - reloads the record so the freshly stored barcode appears.
 */
export class BarcodeGenerateField extends CharField {
    static template = "product_barcode_auto_generate.BarcodeGenerateField";
    // 20.0: CharField declares its props with useProps(charFieldProps), and
    // useProps only defines the keys it is given.
    props = useProps({
        ...charFieldProps,
        canGenerate: t.boolean().optional(),
    });

    setup() {
        super.setup();
        this.orm = useService("orm");
        this.action = useService("action");
        this.notification = useService("notification");
    }

    get showGenerateButton() {
        // Only when empty and not in readonly mode.
        const value = this.props.record.data[this.props.name];
        return this.props.canGenerate && !value && !this.props.readonly;
    }

    async onGenerateClick() {
        const record = this.props.record;
        // Make sure the record exists in DB (it must have an id to call a method).
        if (record.isNew || record.dirty) {
            await record.save();
        }
        try {
            await this.orm.call(
                record.resModel,
                "action_generate_barcode",
                [[record.resId]]
            );
            // Reload the record so the freshly stored barcode is shown.
            await record.load();
        } catch (error) {
            // Surface a clean notification; the server already raises a clear msg.
            this.notification.add(
                error.data && error.data.message
                    ? error.data.message
                    : error.message || "Barcode generation failed",
                { type: "danger" }
            );
        }
    }
}

export const barcodeGenerateField = {
    ...charField,
    component: BarcodeGenerateField,
    displayName: "Barcode (with Generate)",
    supportedTypes: ["char"],
    extractProps(fieldInfo) {
        // Reuse the native CharField props extraction, then add our flag.
        const props = charField.extractProps(fieldInfo);
        props.canGenerate = true;
        return props;
    },
};

registry.category("fields").add("barcode_generate", barcodeGenerateField);
