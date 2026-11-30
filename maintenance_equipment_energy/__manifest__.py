{
    "name": "Consumo eléctrico de equipos",
    "version": "19.0.1.0.0",
    "summary": "Potencia, horas de uso y consumo mensual estimado (kWh) de los "
    "equipos, con totales por ubicación y sede.",
    "author": "Zinapsia",
    "website": "https://www.zinapsia.com",
    "license": "AGPL-3",
    "category": "Supply Chain/Maintenance",
    "depends": ["maintenance_equipment_profile"],
    "data": [
        "views/maintenance_equipment_views.xml",
        "views/maintenance_equipment_location_views.xml",
        "views/res_config_settings_views.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
}
