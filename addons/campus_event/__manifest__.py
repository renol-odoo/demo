{
    'name': "Campus Events",
    'version': '1.0',
    'category': 'Marketing',
    'summary': "Organize campus events and follow the remaining seats",
    'description': """
Campus Events
=============
Organize the events of the campus (talks, workshops, hackathons, ...) and see
at a glance how many seats are still available thanks to a colored badge.
    """,
    'depends': ['base', 'web'],
    'auto_install': True,
    'data': [
        'security/ir.access.csv',
        'views/campus_event_views.xml',
    ],
    'demo': [
        'demo/campus_event_demo.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'campus_event/static/src/**/*',
        ],
        'web.assets_unit_tests': [
            'campus_event/static/tests/**/*',
        ],
    },
    'application': True,
    'author': "Odoo Workshop",
    'license': 'LGPL-3',
}
