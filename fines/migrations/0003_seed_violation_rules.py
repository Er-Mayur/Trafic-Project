from django.db import migrations


def seed_violation_rules(apps, schema_editor):
    ViolationRule = apps.get_model('fines', 'ViolationRule')

    rules = [
        {
            'code': 'LINE_BREAKING',
            'name': 'Lane/Line Breaking',
            'default_description': 'Lane/line discipline violation.',
            'fine_amount': 500,
        },
        {
            'code': 'RED_LIGHT',
            'name': 'Red Light Jump',
            'default_description': 'Crossed stop line during red signal.',
            'fine_amount': 1000,
        },
        {
            'code': 'OVER_SPEEDING',
            'name': 'Over Speeding',
            'default_description': 'Vehicle speed exceeded notified limit.',
            'fine_amount': 1500,
        },
        {
            'code': 'WITHOUT_HELMET',
            'name': 'Without Helmet',
            'default_description': 'Rider or pillion without helmet.',
            'fine_amount': 1000,
        },
        {
            'code': 'NO_SEATBELT',
            'name': 'No Seatbelt',
            'default_description': 'Driver or passenger not wearing seatbelt.',
            'fine_amount': 1000,
        },
        {
            'code': 'WRONG_PARKING',
            'name': 'Wrong Parking',
            'default_description': 'Vehicle parked in no-parking or obstructive zone.',
            'fine_amount': 500,
        },
        {
            'code': 'MOBILE_DRIVING',
            'name': 'Using Mobile While Driving',
            'default_description': 'Using handheld mobile phone while driving.',
            'fine_amount': 5000,
        },
        {
            'code': 'DRUNK_DRIVING',
            'name': 'Drunk Driving',
            'default_description': 'Driving under influence of alcohol.',
            'fine_amount': 10000,
        },
        {
            'code': 'NO_DOCUMENTS',
            'name': 'Driving Without Required Documents',
            'default_description': 'Missing license, insurance, or registration documents.',
            'fine_amount': 5000,
        },
    ]

    for rule in rules:
        ViolationRule.objects.update_or_create(
            code=rule['code'],
            defaults={
                'name': rule['name'],
                'default_description': rule['default_description'],
                'fine_amount': rule['fine_amount'],
            },
        )


def remove_seeded_rules(apps, schema_editor):
    ViolationRule = apps.get_model('fines', 'ViolationRule')
    ViolationRule.objects.filter(
        code__in=[
            'LINE_BREAKING',
            'RED_LIGHT',
            'OVER_SPEEDING',
            'WITHOUT_HELMET',
            'NO_SEATBELT',
            'WRONG_PARKING',
            'MOBILE_DRIVING',
            'DRUNK_DRIVING',
            'NO_DOCUMENTS',
        ]
    ).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('fines', '0002_violationrule_remove_fine_violation_type_and_more'),
    ]

    operations = [
        migrations.RunPython(seed_violation_rules, remove_seeded_rules),
    ]
