from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    energy_days_per_month = fields.Float(
        related="company_id.energy_days_per_month", readonly=False
    )
