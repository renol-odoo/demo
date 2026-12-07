{
    'name': "Home Apps",
    'version': '1.0',
    'category': 'Hidden',
    'summary': "A welcome page displaying all the installed apps",
    'description': """
Home Apps
=========
Replaces the apps dropdown of Odoo Community by a full-page home screen that
displays every installed app as an icon, with a search bar, like the home menu
of Odoo Enterprise.

* the home screen is shown after login and when no app is selected;
* the apps button of the navbar opens it (shortcut: Alt+H);
* type to filter the apps, use the arrow keys and Enter to open one.
    """,
    'depends': ['web'],
    'auto_install': True,
    'data': [
        'views/web_home_apps_actions.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'web_home_apps/static/src/**/*',
        ],
        'web.assets_unit_tests': [
            'web_home_apps/static/tests/**/*',
        ],
    },
    'author': "Odoo Workshop",
    'license': 'LGPL-3',
}
