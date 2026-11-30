from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

DEFAULT_ENERGY_DAYS_PER_MONTH = 30.0


class ResCompany(models.Model):
    _inherit = "res.company"

    energy_days_per_month = fields.Float(
        string="Energy days per month",
        default=DEFAULT_ENERGY_DAYS_PER_MONTH,
        help="Days per month used to estimate the monthly energy consumption "
        "of equipment (rated power x daily usage hours x days per month).",
    )

    @api.constrains("energy_days_per_month")
    def _check_energy_days_per_month(self):
        for company in self:
            if not 0 < company.energy_days_per_month <= 31:
                raise ValidationError(
                    _("Energy days per month must be greater than 0 and at most 31.")
                )
