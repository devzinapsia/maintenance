{
    "name": "Ficha extendida de equipos",
    "version": "20.0.1.0.0",
    "summary": "Código, ubicación jerárquica, sede, criticidad, estado operativo "
    "y datos técnicos genéricos para equipos de mantenimiento.",
    "author": "Zinapsia",
    "website": "https://www.zinapsia.com",
    "license": "AGPL-3",
    "category": "Supply Chain/Maintenance",
    "depends": ["maintenance", "hr"],
    "data": [
        "security/ir.access.csv",
        "data/maintenance_equipment_state_data.xml",
        "views/maintenance_equipment_location_views.xml",
        "views/maintenance_equipment_criticality_views.xml",
        "views/maintenance_equipment_state_views.xml",
        "views/maintenance_equipment_views.xml",
        "wizard/maintenance_category_copy_properties_views.xml",
        "views/maintenance_menus.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
}
