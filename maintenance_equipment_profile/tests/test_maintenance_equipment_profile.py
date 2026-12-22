from psycopg2.errors import UniqueViolation

from odoo.exceptions import AccessError, UserError
from odoo.tests import Form, new_test_user, tagged
from odoo.tests.common import TransactionCase
from odoo.tools import mute_logger


@tagged("post_install", "-at_install")
class TestMaintenanceEquipmentProfile(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.Equipment = cls.env["maintenance.equipment"]
        cls.Location = cls.env["maintenance.equipment.location"]
        cls.State = cls.env["maintenance.equipment.state"]
        cls.company = cls.env.company
        cls.company_2 = cls.env["res.company"].create({"name": "Second company"})

    def _equipment(self, **vals):
        vals.setdefault("name", "Air conditioner")
        return self.Equipment.create(vals)

    # ------------------------------------------------------------------
    # Equipment code uniqueness
    # ------------------------------------------------------------------
    def _assert_duplicate_code(self, vals):
        with mute_logger("odoo.sql_db"), self.assertRaises(UniqueViolation):
            with self.cr.savepoint():
                self._equipment(**vals)

    def test_code_unique_same_company(self):
        self._equipment(equipment_code="EQ-001", company_id=self.company.id)
        self._assert_duplicate_code(
            {"equipment_code": "EQ-001", "company_id": self.company.id}
        )

    def test_code_same_in_other_company(self):
        self._equipment(equipment_code="EQ-001", company_id=self.company.id)
        other = self._equipment(equipment_code="EQ-001", company_id=self.company_2.id)
        self.assertEqual(other.equipment_code, "EQ-001")

    def test_code_unique_without_company(self):
        self._equipment(equipment_code="EQ-002", company_id=False)
        self._assert_duplicate_code({"equipment_code": "EQ-002", "company_id": False})

    def test_code_empty_not_unique(self):
        self._equipment(equipment_code=False)
        self._equipment(equipment_code=False)
        self._equipment(equipment_code="")
        self._equipment(equipment_code="")

    def test_code_not_copied(self):
        equipment = self._equipment(equipment_code="EQ-003")
        self.assertFalse(equipment.copy().equipment_code)

    # ------------------------------------------------------------------
    # Display name and name search
    # ------------------------------------------------------------------
    def test_display_name(self):
        self.assertEqual(self._equipment().display_name, "Air conditioner")
        self.assertEqual(
            self._equipment(serial_no="SN-1").display_name, "Air conditioner/SN-1"
        )
        self.assertEqual(
            self._equipment(equipment_code="EQ-010").display_name,
            "[EQ-010] Air conditioner",
        )
        self.assertEqual(
            self._equipment(equipment_code="EQ-011", serial_no="SN-2").display_name,
            "[EQ-011] Air conditioner/SN-2",
        )

    def test_display_name_follows_code_change(self):
        equipment = self._equipment(equipment_code="EQ-020")
        equipment.equipment_code = "EQ-021"
        self.assertEqual(equipment.display_name, "[EQ-021] Air conditioner")

    def test_name_search(self):
        equipment = self._equipment(
            name="Generator", equipment_code="GEN-777", serial_no="SER-999"
        )
        for term in ("Generator", "GEN-777", "SER-999"):
            ids = [rec[0] for rec in self.Equipment.name_search(term)]
            self.assertIn(equipment.id, ids, term)

    # ------------------------------------------------------------------
    # Location tree and site
    # ------------------------------------------------------------------
    def _tree(self):
        site = self.Location.create({"name": "Site A", "is_site": True})
        area = self.Location.create({"name": "Area", "parent_id": site.id})
        room = self.Location.create({"name": "Room", "parent_id": area.id})
        return site, area, room

    def test_location_complete_name(self):
        site, area, room = self._tree()
        self.assertEqual(room.complete_name, "Site A / Area / Room")
        self.assertEqual(room.display_name, "Site A / Area / Room")

    def test_site_three_levels(self):
        site, area, room = self._tree()
        self.assertEqual(site.site_id, site)
        self.assertEqual(area.site_id, site)
        self.assertEqual(room.site_id, site)
        equipment = self._equipment(physical_location_id=room.id)
        self.assertEqual(equipment.site_id, site)

    def test_site_nearest_ancestor(self):
        site, area, room = self._tree()
        area.is_site = True
        self.assertEqual(room.site_id, area)
        self.assertEqual(site.site_id, site)

    def test_site_follows_moves(self):
        site, area, room = self._tree()
        site_b = self.Location.create({"name": "Site B", "is_site": True})
        equipment = self._equipment(physical_location_id=room.id)
        area.parent_id = site_b
        self.assertEqual(room.site_id, site_b)
        self.assertEqual(equipment.site_id, site_b)
        self.assertEqual(room.complete_name, "Site B / Area / Room")

    def test_site_follows_flag_toggle(self):
        site, area, room = self._tree()
        equipment = self._equipment(physical_location_id=room.id)
        site.is_site = False
        self.assertFalse(equipment.site_id)
        site.is_site = True
        self.assertEqual(equipment.site_id, site)

    def test_location_no_site(self):
        loc = self.Location.create({"name": "Warehouse"})
        self.assertFalse(loc.site_id)

    def test_location_recursion(self):
        site, area, room = self._tree()
        # the ORM parent store detects the cycle first (UserError), the model
        # constraint (ValidationError, a UserError subclass) backs it up
        with self.assertRaises(UserError):
            site.parent_id = room

    def test_location_search_child_of(self):
        site, area, room = self._tree()
        equipment = self._equipment(physical_location_id=room.id)
        found = self.Equipment.search([("physical_location_id", "child_of", site.id)])
        self.assertIn(equipment, found)

    # ------------------------------------------------------------------
    # Operational state default
    # ------------------------------------------------------------------
    def test_default_operational_state(self):
        self.State.create({"name": "Broken", "sequence": -20, "is_available": False})
        available = self.State.create(
            {"name": "Working", "sequence": -10, "is_available": True}
        )
        self.assertEqual(self._equipment().operational_state_id, available)

    def test_default_operational_state_none_available(self):
        self.State.search([]).active = False
        self.assertFalse(self._equipment().operational_state_id)

    def test_default_operational_state_from_form(self):
        available = self.State.create(
            {"name": "Working", "sequence": -10, "is_available": True}
        )
        form = Form(self.Equipment)
        form.name = "Pump"
        self.assertEqual(form.operational_state_id, available)

    # ------------------------------------------------------------------
    # Copy properties wizard
    # ------------------------------------------------------------------
    def _copy_properties(self, source, target):
        wizard = (
            self.env["maintenance.category.copy.properties"]
            .with_context(
                active_model="maintenance.equipment.category", active_id=target.id
            )
            .create({"source_category_id": source.id})
        )
        self.assertEqual(wizard.target_category_id, target)
        wizard.action_copy_properties()

    def test_copy_properties_add_missing(self):
        Category = self.env["maintenance.equipment.category"]
        source = Category.create(
            {
                "name": "PC",
                "equipment_properties_definition": [
                    {"name": "ram_gb", "string": "RAM", "type": "integer", "suffix": "GB"},
                    {"name": "cpu", "string": "Processor", "type": "char"},
                    {
                        "name": "user_partner",
                        "string": "User",
                        "type": "many2one",
                        "comodel": "res.partner",
                    },
                ],
            }
        )
        target = Category.create(
            {
                "name": "Server",
                "equipment_properties_definition": [
                    {"name": "cpu", "string": "CPU (server)", "type": "char"},
                ],
            }
        )
        server = self._equipment(
            name="Server 1", category_id=target.id, equipment_properties={"cpu": "Xeon"}
        )
        self._copy_properties(source, target)
        definition = {p["name"]: p for p in target.equipment_properties_definition}
        self.assertEqual(set(definition), {"ram_gb", "cpu", "user_partner"})
        # existing properties are kept untouched
        self.assertEqual(definition["cpu"]["string"], "CPU (server)")
        self.assertEqual(definition["ram_gb"]["suffix"], "GB")
        self.assertEqual(definition["user_partner"]["comodel"], "res.partner")
        self.assertEqual(server.equipment_properties["cpu"], "Xeon")
        # the source category is not modified
        self.assertEqual(len(source.equipment_properties_definition), 3)

    def test_copy_properties_empty_source(self):
        Category = self.env["maintenance.equipment.category"]
        source = Category.create({"name": "Empty"})
        target = Category.create(
            {
                "name": "Target",
                "equipment_properties_definition": [
                    {"name": "kva", "string": "Power", "type": "float"},
                ],
            }
        )
        self._copy_properties(source, target)
        self.assertEqual(len(target.equipment_properties_definition), 1)

    # ------------------------------------------------------------------
    # Security
    # ------------------------------------------------------------------
    def test_access_rights(self):
        user = new_test_user(self.env, login="maint_user", groups="base.group_user")
        manager = new_test_user(
            self.env,
            login="maint_manager",
            groups="base.group_user,maintenance.group_equipment_manager",
        )
        location = self.Location.create({"name": "Shared"})
        for model in (
            "maintenance.equipment.location",
            "maintenance.equipment.criticality",
            "maintenance.equipment.state",
        ):
            # a plain user can read but not create
            self.env[model].with_user(user).search([])
            with self.assertRaises(AccessError):
                self.env[model].with_user(user).create({"name": "Nope"})
            self.env[model].with_user(manager).create({"name": "Ok"})
        self.assertTrue(location.with_user(user).complete_name)
        with self.assertRaises(AccessError):
            self.env["maintenance.category.copy.properties"].with_user(user).create({})

    def test_location_multi_company_rule(self):
        user = new_test_user(
            self.env,
            login="maint_user_c1",
            groups="base.group_user",
            company_id=self.company.id,
            company_ids=[self.company.id],
        )
        own = self.Location.create({"name": "Own", "company_id": self.company.id})
        shared = self.Location.create({"name": "Shared", "company_id": False})
        other = self.Location.create({"name": "Other", "company_id": self.company_2.id})
        visible = self.Location.with_user(user).search([])
        self.assertIn(own, visible)
        self.assertIn(shared, visible)
        self.assertNotIn(other, visible)

    def test_access_matrix(self):
        """Operations allowed to each kind of user on every model."""
        users = {
            "portal": new_test_user(self.env, login="maint_portal", groups="base.group_portal"),
            "user": new_test_user(self.env, login="maint_plain", groups="base.group_user"),
            "manager": new_test_user(
                self.env,
                login="maint_boss",
                groups="base.group_user,maintenance.group_equipment_manager",
            ),
        }
        everything = {"read", "write", "create", "unlink"}
        catalog = {"portal": set(), "user": {"read"}, "manager": everything}
        expected = {
            "maintenance.equipment.location": catalog,
            "maintenance.equipment.criticality": catalog,
            "maintenance.equipment.state": catalog,
            "maintenance.category.copy.properties": {
                "portal": set(),
                "user": set(),
                "manager": everything,
            },
        }
        for model, by_user in expected.items():
            for kind, operations in by_user.items():
                with self.subTest(model=model, user=kind):
                    records = self.env[model].with_user(users[kind])
                    allowed = {op for op in everything if records.has_access(op)}
                    self.assertEqual(allowed, operations)

    def test_location_multi_company_rule_applies_to_managers(self):
        manager = new_test_user(
            self.env,
            login="maint_manager_c1",
            groups="base.group_user,maintenance.group_equipment_manager",
            company_id=self.company.id,
            company_ids=[self.company.id],
        )
        own = self.Location.create({"name": "Own", "company_id": self.company.id})
        shared = self.Location.create({"name": "Shared", "company_id": False})
        other = self.Location.create({"name": "Other", "company_id": self.company_2.id})
        locations = (own | shared | other).with_user(manager)
        for operation in ("read", "write", "unlink"):
            with self.subTest(operation=operation):
                self.assertEqual(locations._filtered_access(operation), (own | shared))
        with self.assertRaises(AccessError):
            self.Location.with_user(manager).create(
                {"name": "Nope", "company_id": self.company_2.id}
            )

    def test_views_load(self):
        for model, xmlid, view_type in (
            ("maintenance.equipment", "maintenance.hr_equipment_view_form", "form"),
            ("maintenance.equipment", "maintenance.hr_equipment_view_tree", "list"),
            ("maintenance.equipment", "maintenance.hr_equipment_view_search", "search"),
            ("maintenance.equipment.location", False, "form"),
            ("maintenance.equipment.location", False, "list"),
            ("maintenance.equipment.location", False, "search"),
            ("maintenance.equipment.criticality", False, "list"),
            ("maintenance.equipment.state", False, "list"),
            ("maintenance.category.copy.properties", False, "form"),
        ):
            with self.subTest(model=model, view_type=view_type):
                view_id = self.env.ref(xmlid).id if xmlid else False
                arch = self.env[model].get_view(view_id, view_type)["arch"]
                if xmlid:
                    self.assertIn('name="equipment_code"', arch)

    def test_internal_responsible_without_company(self):
        employee = self.env["hr.employee"].create({"name": "Technician"})
        equipment = self._equipment(
            company_id=False, internal_responsible_id=employee.id
        )
        self.assertEqual(equipment.internal_responsible_id, employee)

    def test_location_company_consistency(self):
        parent = self.Location.create({"name": "C2 site", "company_id": self.company_2.id})
        with self.assertRaises(UserError):
            with self.cr.savepoint():
                self.Location.create(
                    {
                        "name": "C1 room",
                        "company_id": self.company.id,
                        "parent_id": parent.id,
                    }
                )
