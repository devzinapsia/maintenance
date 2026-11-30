from odoo import fields, models


class MaintenanceEquipmentState(models.Model):
    """Configurable operational states. Business logic must rely on the
    flags (e.g. ``is_available``), never on the state name."""

    _name = "maintenance.equipment.state"
    _description = "Maintenance Equipment Operational State"
    _order = "sequence, id"

    name = fields.Char(required=True, translate=True)
    sequence = fields.Integer(default=10)
    color = fields.Integer(string="Color")
    active = fields.Boolean(default=True)
    is_available = fields.Boolean(
        string="Available for use",
        help="Equipment in this state is available for use.",
    )
