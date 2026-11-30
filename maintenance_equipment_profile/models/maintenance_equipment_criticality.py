from odoo import fields, models


class MaintenanceEquipmentCriticality(models.Model):
    """Configurable criticality levels. Business logic must rely on the
    flags (e.g. ``requires_approval``), never on the level name."""

    _name = "maintenance.equipment.criticality"
    _description = "Maintenance Equipment Criticality"
    _order = "sequence, id"

    name = fields.Char(required=True, translate=True)
    sequence = fields.Integer(default=10)
    color = fields.Integer(string="Color")
    active = fields.Boolean(default=True)
    requires_approval = fields.Boolean(
        string="Requires approval",
        help="Work on equipment with this criticality level requires approval.",
    )
