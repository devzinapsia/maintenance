from odoo import _, api, fields, models
from odoo.exceptions import UserError


class MaintenanceCategoryCopyProperties(models.TransientModel):
    """Copy the equipment properties definition of another category into
    the target one. Properties whose technical name already exists in the
    target are kept as they are, so values already set on equipment are
    never lost."""

    _name = "maintenance.category.copy.properties"
    _description = "Copy equipment properties from another category"

    target_category_id = fields.Many2one(
        "maintenance.equipment.category",
        string="Target category",
        required=True,
        readonly=True,
        ondelete="cascade",
    )
    source_category_id = fields.Many2one(
        "maintenance.equipment.category",
        string="Copy from category",
        required=True,
        ondelete="cascade",
        domain="[('id', '!=', target_category_id)]",
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        if (
            "target_category_id" in fields_list
            and self.env.context.get("active_model") == "maintenance.equipment.category"
            and self.env.context.get("active_id")
        ):
            res["target_category_id"] = self.env.context["active_id"]
        return res

    def action_copy_properties(self):
        self.ensure_one()
        target = self.target_category_id
        source = self.source_category_id
        if source == target:
            raise UserError(_("Choose a category different from the target one."))
        target_definition = list(target.equipment_properties_definition or [])
        existing_names = {prop["name"] for prop in target_definition}
        new_properties = [
            dict(prop)
            for prop in source.equipment_properties_definition or []
            if prop["name"] not in existing_names
        ]
        if new_properties:
            target.equipment_properties_definition = target_definition + new_properties
        return {"type": "ir.actions.act_window_close"}
