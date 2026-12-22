===========================
Maintenance Website Request
===========================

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

**Table of contents**

.. contents::
   :local:

Configuration
=============

No configuration is needed. Assign a **Maintenance team** to each
equipment so the form can filter it by department.

Usage
=====

Log in and open **Maintenance request** in the website menu, or go to
``/maintenance/request``. Fill in the form (the description needs at least
10 characters) and send it.

The request appears in **Maintenance ‣ Maintenance ‣ Maintenance
Requests**. The user who sent it follows it, even when it was requested on
behalf of another employee.

Bug Tracker
===========

Bugs are tracked on
`GitHub Issues <https://github.com/devzinapsia/maintenance/issues>`_.
In case of trouble, please check there if your issue has already been
reported.

Credits
=======

Authors
-------

* Zinapsia

Maintainers
-----------

This module is maintained by Zinapsia.

This module is part of the
`maintenance <https://github.com/devzinapsia/maintenance>`_ project.
