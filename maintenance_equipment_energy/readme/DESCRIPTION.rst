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
