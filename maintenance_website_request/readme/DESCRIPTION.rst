This version of the module targets Odoo 20.0.

Adds a form to the website where employees report faulty equipment. Each
submission creates a corrective maintenance request.

* The form asks for the employee who requests the maintenance, the
  department (maintenance team), the equipment, the priority and a
  description, with an optional attachment (image, PDF, Word or text,
  up to 10 MB; the server checks the content of the file).
* Choosing a department filters the equipment of that team.
* **An internal user is required**: visitors are sent to the login page
  and portal users have no access. The website menu is only shown to
  internal users.
* Users only see the employees, teams and equipment of their own
  companies, plus the ones without company.
