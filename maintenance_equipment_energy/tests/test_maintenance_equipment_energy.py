from odoo.exceptions import ValidationError
from odoo.tests import new_test_user, tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install")
class TestMaintenanceEquipmentEnergy(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Equipment = cls.env["maintenance.equipment"]
        Location = cls.env["maintenance.equipment.location"]
        cls.company = cls.env.company
        cls.company.energy_days_per_month = 30
        cls.site = Location.create({"name": "Site", "is_site": True})
        cls.area = Location.create({"name": "Area", "parent_id": cls.site.id})
        cls.room = Location.create({"name": "Room", "parent_id": cls.area.id})
        cls.other_site = Location.create({"name": "Other site", "is_site": True})

    def _equipment(self, power, hours, location=None, **vals):
        vals.update(
            name="Equipment",
            rated_power_kw=power,
            daily_usage_hours=hours,
            physical_location_id=location.id if location else False,
        )
        return self.Equipment.create(vals)

    def test_monthly_kwh(self):
        equipment = self._equipment(2.5, 8)
        self.assertAlmostEqual(equipment.monthly_kwh, 600.0)
        equipment.daily_usage_hours = 4
        self.assertAlmostEqual(equipment.monthly_kwh, 300.0)

    def test_monthly_kwh_follows_company_setting(self):
        equipment = self._equipment(1, 10)
        self.company.energy_days_per_month = 22
        self.assertAlmostEqual(equipment.monthly_kwh, 220.0)

    def test_monthly_kwh_settings(self):
        settings = self.env["res.config.settings"].create({"energy_days_per_month": 20})
        settings.execute()
        self.assertEqual(self.company.energy_days_per_month, 20)

    def test_monthly_kwh_without_company(self):
        self.company.energy_days_per_month = 22
        equipment = self._equipment(1, 10, company_id=False)
        self.assertAlmostEqual(equipment.monthly_kwh, 300.0)

    def test_location_sum_includes_children(self):
        self._equipment(1, 10, self.site)  # 300
        self._equipment(2, 5, self.area)  # 300
        self._equipment(1, 1, self.room)  # 30
        self._equipment(5, 5, self.other_site)  # 750
        self._equipment(5, 5)  # no location: 750
        self.env.invalidate_all()
        self.assertAlmostEqual(self.room.monthly_kwh, 30.0)
        self.assertAlmostEqual(self.area.monthly_kwh, 330.0)
        self.assertAlmostEqual(self.site.monthly_kwh, 630.0)
        self.assertAlmostEqual(self.other_site.monthly_kwh, 750.0)

    def test_location_sum_excludes_archived_equipment(self):
        self._equipment(1, 10, self.room)
        archived = self._equipment(1, 10, self.room)
        archived.active = False
        self.env.invalidate_all()
        self.assertAlmostEqual(self.site.monthly_kwh, 300.0)

    def test_location_sum_includes_archived_sublocation(self):
        self._equipment(1, 10, self.room)
        self.room.active = False
        self.env.invalidate_all()
        self.assertAlmostEqual(self.site.monthly_kwh, 300.0)

    def test_location_sum_respects_record_rules(self):
        # plain users only see the equipment of their companies (core rule)
        user = new_test_user(
            self.env,
            login="energy_user",
            groups="base.group_user",
            company_id=self.company.id,
            company_ids=[self.company.id],
        )
        other_company = self.env["res.company"].create({"name": "Other company"})
        shared_room = self.env["maintenance.equipment.location"].create(
            {"name": "Shared room", "company_id": False}
        )
        self._equipment(1, 10, shared_room)  # 300
        self._equipment(5, 5, shared_room, company_id=other_company.id)  # 750
        self.env.invalidate_all()
        both = shared_room.with_context(allowed_company_ids=[self.company.id, other_company.id])
        self.assertAlmostEqual(both.monthly_kwh, 1050.0)
        self.assertAlmostEqual(shared_room.with_user(user).monthly_kwh, 300.0)

    def test_grouped_sum(self):
        self._equipment(1, 10, self.room)
        self._equipment(1, 10, self.area)
        groups = self.Equipment._read_group(
            [("site_id", "=", self.site.id)], ["site_id"], ["monthly_kwh:sum"]
        )
        self.assertAlmostEqual(groups[0][1], 600.0)

    def test_invalid_values(self):
        with self.assertRaises(ValidationError):
            self._equipment(-1, 5)
        with self.assertRaises(ValidationError):
            self._equipment(1, 25)
        with self.assertRaises(ValidationError):
            self.company.energy_days_per_month = 0
