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
