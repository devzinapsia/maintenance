from odoo.tests import HttpCase, new_test_user, tagged
from odoo.tools import mute_logger


@tagged("post_install", "-at_install")
class TestMaintenanceWebsiteRequest(HttpCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.team = cls.env["maintenance.team"].create({"name": "Web team"})
        cls.employee = cls.env["hr.employee"].create({"name": "Web employee"})
        cls.equipment = cls.env["maintenance.equipment"].create(
            {"name": "Web equipment", "maintenance_team_id": cls.team.id}
        )
        cls.other_equipment = cls.env["maintenance.equipment"].create(
            {
                "name": "Other equipment",
                "maintenance_team_id": cls.env["maintenance.team"].create({"name": "Other"}).id,
            }
        )

        cls.user = new_test_user(cls.env, login="web_user", groups="base.group_user")
        cls.portal_user = new_test_user(cls.env, login="web_portal", groups="base.group_portal")
        cls.other_company = cls.env["res.company"].create({"name": "Other company"})
        cls.foreign_equipment = cls.env["maintenance.equipment"].create(
            {"name": "Foreign equipment", "company_id": cls.other_company.id}
        )
        cls.foreign_employee = cls.env["hr.employee"].create(
            {"name": "Foreign employee", "company_id": cls.other_company.id}
        )

    def setUp(self):
        super().setUp()
        self.authenticate("web_user", "web_user")

    def _requests(self):
        return self.env["maintenance.request"].search([("equipment_id", "=", self.equipment.id)])

    def _submit(self, files=None, **values):
        data = {
            "csrf_token": self.csrf_token(),
            "employee_id": self.employee.id,
            "maintenance_team_id": self.team.id,
            "equipment_id": self.equipment.id,
            "description": "The screen does not turn on",
            "priority": "3",
            **values,
        }
        return self.url_open("/maintenance/request/submit", data=data, files=files)

    def test_form_renders(self):
        response = self.url_open("/maintenance/request")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Solicitud de Mantenimiento", response.text)
        self.assertIn("Web equipment", response.text)
        self.assertEqual(response.text.count('data-icon="star"'), 3)

    def test_submit_creates_request_with_attachment(self):
        content = b"%PDF-1.4 synthetic \x00\xff"
        response = self._submit(files={"attachment": ("photo.pdf", content, "application/pdf")})
        self.assertEqual(response.status_code, 200)
        self.assertIn("/maintenance/request/thanks", response.url)
        created = self._requests()
        self.assertEqual(len(created), 1)
        self.assertEqual(created.employee_id, self.employee)
        self.assertEqual(created.maintenance_team_id, self.team)
        self.assertEqual(created.maintenance_type, "corrective")
        self.assertEqual(created.priority, "3")
        self.assertEqual(created.state, "normal")
        self.assertTrue(created.schedule_date)
        self.assertIn("The screen does not turn on", created.description)
        attachment = self.env["ir.attachment"].search(
            [("res_model", "=", "maintenance.request"), ("res_id", "=", created.id)]
        )
        self.assertEqual(attachment.name, "photo.pdf")
        self.assertEqual(attachment.raw.content, content)

    def test_submit_without_attachment(self):
        self._submit()
        self.assertEqual(len(self._requests()), 1)

    def test_submit_validates_description(self):
        response = self._submit(description="short")
        self.assertIn("al menos 10 caracteres", response.text)
        self.assertFalse(self._requests())

    def test_equipment_by_team(self):
        result = self.make_jsonrpc_request("/maintenance/get_equipments", {"team_id": self.team.id})
        self.assertEqual([equipment["name"] for equipment in result], ["Web equipment"])

    # Access

    def test_user_can_follow_request_of_another_employee(self):
        self._submit()
        self.assertTrue(self._requests().with_user(self.user).has_access("read"))

    def test_anonymous_must_log_in(self):
        self.authenticate(None, None)
        for url in ("/maintenance/request", "/maintenance/request/thanks"):
            response = self.url_open(url)
            self.assertIn("/web/login", response.url)
            self.assertNotIn("Web employee", response.text)
        response = self._submit()
        self.assertNotIn("/maintenance/request/thanks", response.url)
        self.assertFalse(self._requests())
        response = self._call_equipments()
        self.assertIn("error", response.json())
        self.assertNotIn("result", response.json())

    def _call_equipments(self):
        return self.url_open(
            "/maintenance/get_equipments",
            json={"jsonrpc": "2.0", "method": "call", "params": {}},
        )

    @mute_logger("odoo.http")
    def test_portal_user_is_forbidden(self):
        self.authenticate("web_portal", "web_portal")
        for url in ("/maintenance/request", "/maintenance/request/thanks"):
            self.assertEqual(self.url_open(url).status_code, 403)
        self.assertEqual(self._submit().status_code, 403)
        self.assertFalse(self._requests())
        self.assertNotIn("Web equipment", self._call_equipments().text)

    def test_other_companies_are_not_visible(self):
        response = self.url_open("/maintenance/request")
        self.assertIn("Web employee", response.text)
        self.assertNotIn("Foreign", response.text)
        names = [equipment["name"] for equipment in self._call_equipments().json()["result"]]
        self.assertIn("Web equipment", names)
        self.assertNotIn("Foreign equipment", names)

        self.user.company_ids += self.other_company
        response = self.url_open("/maintenance/request")
        self.assertIn("Foreign equipment", response.text)
        self.assertIn("Foreign employee", response.text)

    def test_submit_rejects_records_the_user_cannot_read(self):
        count = self.env["maintenance.request"].search_count([])
        for values in (
            {"equipment_id": self.foreign_equipment.id},
            {"employee_id": self.foreign_employee.id},
            {"maintenance_team_id": 999999999},
            {"equipment_id": "abc"},
        ):
            with self.subTest(values=values):
                response = self._submit(**values)
                self.assertNotIn("/thanks", response.url)
                self.assertIn("no es válido", response.text)
        self.assertEqual(self.env["maintenance.request"].search_count([]), count)

    def test_menu_only_for_internal_users(self):
        link = 'href="/maintenance/request"'
        self.assertIn(link, self.url_open("/").text)
        self.authenticate("web_portal", "web_portal")
        self.assertNotIn(link, self.url_open("/").text)
        self.authenticate(None, None)
        self.assertNotIn(link, self.url_open("/").text)
