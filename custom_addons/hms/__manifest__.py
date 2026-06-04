{
    'name': 'Hospitals Management System (HMS)',
    'version': '1.0',
    'summary': 'Module for managing hospitals, departments, doctors, and patients',
    'category': 'Medical',
    'depends': ['base'],
    'data': [
        'security/hms_security.xml',
        'security/ir.model.access.csv',
        'views/hms_views.xml',
        'reports/patient_report.xml',
    ],
    'installable': True,
    'application': True,
}