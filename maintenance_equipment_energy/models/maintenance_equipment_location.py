from collections import defaultdict

from odoo import api, fields, models


class MaintenanceEquipmentLocation(models.Model):
    _inherit = "maintenance.equipment.location"

    monthly_kwh = fields.Float(
        string="Monthly consumption (kWh)",
        compute="_compute_monthly_kwh",
        digits=(16, 2),
        help="Monthly consumption of the active equipment in this location "
        "and all its sub-locations.",
    )

    # The total depends on the equipment the current user may read (record
    # rules, allowed companies): never share the cached value across users.
    @api.depends_context("uid", "allowed_company_ids")
    def _compute_monthly_kwh(self):
        locations = self.filtered("id")
        (self - locations).monthly_kwh = 0.0
        if not locations:
            return
        # active_test=False so sub-locations that were archived still count;
        # archived equipment is excluded explicitly.
        groups = (
            self.env["maintenance.equipment"]
            .with_context(active_test=False)
            ._read_group(
                [
                    ("physical_location_id", "child_of", locations.ids),
                    ("active", "=", True),
                ],
                ["physical_location_id"],
                ["monthly_kwh:sum"],
            )
        )
        kwh_by_path = defaultdict(float)
        for location, kwh in groups:
            kwh_by_path[location.parent_path] += kwh
        for location in locations:
            location.monthly_kwh = sum(
                kwh
                for path, kwh in kwh_by_path.items()
                if path.startswith(location.parent_path)
            )
