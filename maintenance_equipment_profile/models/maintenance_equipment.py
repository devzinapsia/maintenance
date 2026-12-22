from odoo import api, fields, models


class MaintenanceEquipment(models.Model):
    _inherit = "maintenance.equipment"
    _rec_names_search = ("name", "equipment_code", "serial_no")

    # Unique per company only when a code is set. COALESCE makes equipment
    # without company ("visible to all") share one namespace, since NULL
    # values never collide in a plain unique constraint.
    _equipment_code_company_uniq = models.UniqueIndex(
        "(COALESCE(company_id, 0), equipment_code) "
        "WHERE equipment_code IS NOT NULL AND equipment_code <> ''",
        "Another equipment of the same company already uses this equipment code.",
    )

    equipment_code = fields.Char(
        string="Equipment code", index="btree_not_null", copy=False
    )
    physical_location_id = fields.Many2one(
        "maintenance.equipment.location",
        string="Physical location",
        index="btree_not_null",
        ondelete="restrict",
        check_company=True,
    )
    site_id = fields.Many2one(
        related="physical_location_id.site_id",
        string="Site",
        store=True,
        index="btree_not_null",
    )
    location_detail = fields.Char(
        string="Location detail",
        help="Exact place inside the location (unit, room, desk...).",
    )
    brand = fields.Char()
    asset_tag = fields.Char(string="Asset tag", copy=False)
    fixed_asset_code = fields.Char(string="Fixed asset code", copy=False)
    criticality_id = fields.Many2one(
        "maintenance.equipment.criticality",
        string="Criticality",
        tracking=True,
        index="btree_not_null",
        ondelete="restrict",
    )
    operational_state_id = fields.Many2one(
        "maintenance.equipment.state",
        string="Operational state",
        tracking=True,
        index="btree_not_null",
        ondelete="restrict",
        default=lambda self: self._default_operational_state_id(),
    )
    purchase_year = fields.Integer(string="Purchase year")
    service_partner_id = fields.Many2one(
        "res.partner", string="Technical service", check_company=True
    )
    service_contact = fields.Char(string="Technical service contact")
    # No check_company: hr.employee.company_id is required, so it would make
    # the field unusable on equipment without company (same as the native
    # hr_maintenance employee_id).
    internal_responsible_id = fields.Many2one(
        "hr.employee", string="Internal responsible"
    )
    manual_url = fields.Char(string="Manual / datasheet")

    @api.model
    def _default_operational_state_id(self):
        return self.env["maintenance.equipment.state"].search(
            [("is_available", "=", True)], limit=1
        )

    @api.depends("equipment_code")
    def _compute_display_name(self):
        super()._compute_display_name()
        for equipment in self:
            if equipment.equipment_code:
                equipment.display_name = (
                    f"[{equipment.equipment_code}] {equipment.display_name}"
                )
