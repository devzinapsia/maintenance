============================
Consumo eléctrico de equipos
============================

This version of the module targets Odoo 20.0.

Adds an estimate of the electrical consumption of maintenance equipment,
on top of the equipment profile (``maintenance_equipment_profile``). It
is a separate module because not every customer needs it.

* On the equipment: rated power (kW), daily usage (hours) and the
  estimated monthly consumption (kWh), computed as
  ``rated power x daily usage hours x days per month``.
* The days per month are a per-company setting (30 by default).
  Equipment without a company always uses 30, so the value never
  depends on the company of the user who saved it.
* On each location: the monthly consumption of the active equipment in
  that location **and all its sub-locations**, to answer "how much do
  this area / site consume?". It is computed on the fly (not stored).

The monthly consumption is stored on the equipment and summed when
equipment is grouped (e.g. by site or location) and in the list total.

**Table of contents**

.. contents::
   :local:

Configuration
=============

Go to **Maintenance ‣ Configuration ‣ Settings**, block **Energy
consumption**, and set **Energy days per month** (greater than 0 and at
most 31; default 30). The setting is per company; changing it
recomputes the monthly consumption of that company's equipment.

Usage
=====

On the equipment form, fill **Rated power (kW)** and **Daily usage
(hours)** (between 0 and 24) in the **Energy** tab; the monthly
consumption is computed automatically.

In the equipment list, **Rated power (kW)** and **Monthly consumption
(kWh)** are optional columns; the consumption is totalled at the bottom
and per group when grouping, e.g. by site or physical location.

In **Maintenance ‣ Configuration ‣ Locations**, each location shows the
monthly consumption of the active equipment located in it or in any of
its sub-locations (archived sub-locations included, archived equipment
excluded). Like any total, it only counts the equipment the current
user is allowed to see.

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
