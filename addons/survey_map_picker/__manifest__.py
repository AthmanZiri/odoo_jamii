{
    'name': 'Survey Map Picker',
    'version': '1.0',
    'category': 'Marketing/Surveys',
    'summary': 'Add a map picker (GPS) field type to surveys',
    'depends': ['survey'],
    'data': [
        'views/survey_question_views.xml',
        'views/survey_templates.xml',
    ],
    'assets': {
        'survey.survey_assets': [
            'survey_map_picker/static/src/css/survey_widgets.css',
            'survey_map_picker/static/src/js/survey_widgets.js',
        ],
    },
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
