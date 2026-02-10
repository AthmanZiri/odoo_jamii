{
    'name': 'Jamii Management',
    'version': '1.0',
    'summary': 'Manage Ghanahola Jamii Group Households, Contributions, and Assessments',
    'description': """
        Jamii Management System for Ghanahola Residents.
        - Household Management
        - Configurable Scoring & Categorization
        - Integration with Odoo Accounting, Surveys, and Expenses
        - KCB/M-Pesa Payment Integration
    """,
    'category': 'Community',
    'author': 'Antigravity',
    'depends': ['base', 'mail', 'account', 'hr_expense', 'website', 'base_setup'],
    'data': [
        'security/ir.model.access.csv',
        'data/jamii_data.xml',
        'data/jamii_scoring_data.xml',
        'data/jamii_score_matrix_data.xml',
        'views/registration_templates.xml',
        'views/jamii_views.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'jamii_management/static/src/js/registration.js',
        ],
        'web.assets_backend': [
            'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css',
            'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js',
            'jamii_management/static/src/js/jamii_property_map.js',
            'jamii_management/static/src/xml/jamii_property_map.xml',
            'jamii_management/static/src/js/jamii_dashboard.js',
            'jamii_management/static/src/xml/jamii_dashboard.xml',
        ],
    },
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}
