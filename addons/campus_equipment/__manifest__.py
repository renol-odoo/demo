{
    'name': "Campus Lab Equipment",
    'version': '1.0',
    'category': 'Services',
    'summary': "Let students borrow lab equipment, approved by lab managers",
    'description': """
Campus Lab Equipment
====================
Students (Lab Users) can request to borrow lab equipment (laptops, cameras,
Raspberry Pi, ...). Lab Managers review and approve or refuse those requests.
    """,
    'depends': ['base', 'web'],
    'auto_install': True,
    'data': [
        'security/campus_equipment_security.xml',
        'security/ir.access.csv',
        'views/campus_equipment_views.xml',
        'views/campus_equipment_loan_views.xml',
        'views/campus_equipment_menus.xml',
    ],
    'demo': [
        'demo/campus_equipment_demo.xml',
    ],
    'application': True,
    'author': "Odoo Workshop",
    'license': 'LGPL-3',
}
