from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class MaintenanceEquipmentLocation(models.Model):
    """Free-form physical location tree for equipment (e.g. Site > Area,
    or Plant > Building > Line). Independent from stock locations and HR
    departments on purpose."""

    _name = "maintenance.equipment.location"
    _description = "Maintenance Equipment Location"
    _parent_name = "parent_id"
    _parent_store = True
    _rec_name = "complete_name"
    _order = "complete_name, id"
    _check_company_auto = True

    name = fields.Char(required=True, index="trigram")
    complete_name = fields.Char(
        string="Full location name",
        compute="_compute_complete_name",
        recursive=True,
        store=True,
    )
    parent_id = fields.Many2one(
        "maintenance.equipment.location",
        string="Parent location",
        index=True,
        ondelete="restrict",
        check_company=True,
    )
    parent_path = fields.Char(index=True)
    child_ids = fields.One2many(
        "maintenance.equipment.location", "parent_id", string="Sub-locations"
    )
    is_site = fields.Boolean(
        string="Is a site",
        help="Mark this location as a site. Equipment located here or in any "
        "of its sub-locations gets this location as its site.",
    )
    site_id = fields.Many2one(
        "maintenance.equipment.location",
        string="Site",
        compute="_compute_site_id",
        recursive=True,
        store=True,
        index="btree_not_null",
        help="Closest location in the hierarchy (itself included) marked as "
        "a site.",
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        default=lambda self: self.env.company,
        index=True,
    )
    active = fields.Boolean(default=True)
    note = fields.Text()

    @api.depends("name", "parent_id.complete_name")
    def _compute_complete_name(self):
        for location in self:
            if location.parent_id:
                location.complete_name = (
                    f"{location.parent_id.complete_name} / {location.name}"
                )
            else:
                location.complete_name = location.name

    @api.depends("is_site", "parent_id.site_id")
    def _compute_site_id(self):
        for location in self:
            if location.is_site:
                location.site_id = location
            else:
                location.site_id = location.parent_id.site_id

    @api.constrains("parent_id")
    def _check_location_recursion(self):
        if self._has_cycle():
            raise ValidationError(_("You cannot create recursive locations."))
