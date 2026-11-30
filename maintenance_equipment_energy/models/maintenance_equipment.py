from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

from .res_company import DEFAULT_ENERGY_DAYS_PER_MONTH


class MaintenanceEquipment(models.Model):
    _inherit = "maintenance.equipment"

    rated_power_kw = fields.Float(string="Rated power (kW)", digits=(16, 3))
    daily_usage_hours = fields.Float(string="Daily usage (hours)", digits=(16, 2))
    monthly_kwh = fields.Float(
        string="Monthly consumption (kWh)",
        compute="_compute_monthly_kwh",
        store=True,
        digits=(16, 2),
        aggregator="sum",
        help="Rated power x daily usage hours x the company's energy days "
        "per month (30 for equipment without company).",
    )

    @api.depends("rated_power_kw", "daily_usage_hours", "company_id.energy_days_per_month")
    def _compute_monthly_kwh(self):
        for equipment in self:
            # Equipment without company ("visible to all") must not depend on
            # the company of whoever triggered the computation.
            days = (
                equipment.company_id.energy_days_per_month
                if equipment.company_id
                else DEFAULT_ENERGY_DAYS_PER_MONTH
            )
            equipment.monthly_kwh = (
                equipment.rated_power_kw * equipment.daily_usage_hours * days
            )

    @api.constrains("rated_power_kw", "daily_usage_hours")
    def _check_energy_values(self):
        for equipment in self:
            if equipment.rated_power_kw < 0:
                raise ValidationError(_("The rated power cannot be negative."))
            if not 0 <= equipment.daily_usage_hours <= 24:
                raise ValidationError(_("Daily usage must be between 0 and 24 hours."))
