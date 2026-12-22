from odoo.tests import HttpCase, tagged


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

    def _requests(self):
        return self.env["maintenance.request"].search([("equipment_id", "=", self.equipment.id)])

    def _submit(self, files=None, **values):
        self.authenticate(None, None)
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
