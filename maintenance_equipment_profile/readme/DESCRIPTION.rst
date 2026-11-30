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
