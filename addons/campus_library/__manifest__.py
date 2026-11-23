{
    'name': "Campus Library",
    'version': '1.0',
    'category': 'Services',
    'summary': "Manage the books of the campus library and their loans",
    'description': """
Campus Library
==============
Librarians register the members of the library (students and staff), the books,
and the loans. The due date of a loan depends on the type of member.
    """,
    'depends': ['base', 'web'],
    'auto_install': True,
    'data': [
        'security/ir.access.csv',
        'views/campus_library_member_views.xml',
        'views/campus_library_book_views.xml',
        'views/campus_library_loan_views.xml',
        'views/campus_library_menus.xml',
    ],
    'demo': [
        'demo/campus_library_demo.xml',
    ],
    'application': True,
    'author': "Odoo Workshop",
    'license': 'LGPL-3',
}
