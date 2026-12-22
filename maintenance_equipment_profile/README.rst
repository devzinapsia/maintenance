==========================
Ficha extendida de equipos
==========================

This version of the module targets Odoo 20.0.

Adds a generic, industry-agnostic profile to maintenance equipment. The
module only adds structure; each customer configures its own catalogs
and equipment attributes afterwards.

It follows a three-layer design:

* **Core fields** on the equipment, valid for any equipment of any
  industry, or used by business logic: equipment code, physical
  location, site, location detail, brand, asset tag, fixed asset code,
  criticality, operational state, purchase year, technical service and
  its contact, internal responsible and a manual / datasheet link.
* **Configurable catalogs** (instead of fixed selections) for values
  that change from one customer to another: a hierarchical location
  tree, criticality levels and operational states. Business logic reads
  their flags (``is_site``, ``requires_approval``, ``is_available``),
  never their names.
* **Native category properties** (Odoo's equipment properties, defined
  per equipment category) for every attribute that describes a *type* of
  equipment, e.g. RAM or processor for PCs, cooling capacity for air
  conditioners, kVA for generators. No development is needed for them.

The equipment code is optional but unique per company when set (empty
codes are allowed on any number of equipment). It is shown in the
equipment display name (``[EQ-001] Air conditioner``) and equipment can
be found by code, name or serial number from any equipment field.

The site of an equipment is the closest location in its location
hierarchy (the location itself included) marked as a site, so equipment
can be filtered and grouped by site whatever the depth of the tree. It is
kept up to date when locations are moved or the site flag changes.

Three generic operational states are created on install (Operational,
which is available for use, Under maintenance and Out of service). New
equipment gets the first active state, by sequence, that is available
for use.

**Table of contents**

.. contents::
   :local:

Configuration
=============

Go to **Maintenance ‣ Configuration** (maintenance managers only):

* **Locations**: build the location tree (e.g. Site > Area, or
  Plant > Building > Line) and check **Is a site** on the level that
  represents a site. Locations are multi-company: a location with no
  company is visible to all companies, and a sub-location must belong
  to the same company as its parent (or to none). Archive a location
  instead of deleting it; locations in use cannot be deleted.
* **Criticality levels**: create the levels used by the customer
  (order them by dragging) and check **Requires approval** on the levels
  that will require approval.
* **Operational states**: rename, reorder, archive or add states. Check
  **Available for use** on the states in which the equipment can be
  used; the first one by sequence is the default for new equipment.

Equipment attributes that describe a type of equipment are defined as
properties of each **equipment category** (open an equipment of that
category and use **Add Properties**). To reuse the attributes of another
category, open the target category in **Maintenance ‣ Configuration ‣
Equipment Categories** and use **Actions ‣ Copy attributes from another
category**: the properties of the chosen category are added to the
target one; properties that already exist in the target (same technical
name) are left unchanged, so no value already set on equipment is lost.

Usage
=====

On the equipment form, the identification block (below the category and
team) holds the equipment code, physical location, site (computed,
shown once a site is found), location detail, brand, asset tag, fixed
asset code, criticality and operational state. Criticality and
operational state changes are tracked in the chatter. The **Technical
data** tab holds the purchase year, the manual / datasheet link, the
internal responsible employee, and the technical service and its
contact.

In the equipment list, the code, physical location and operational state
are shown by default; brand, site and criticality are optional columns.

In the equipment search you can:

* search by equipment code, brand, asset tag, physical location
  (including its sub-locations), criticality and operational state;
* filter equipment whose operational state is **Not available**;
* group by site, physical location, criticality and operational state.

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
