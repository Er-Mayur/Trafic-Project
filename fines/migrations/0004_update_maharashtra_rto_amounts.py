from django.db import migrations


def update_maharashtra_rule_amounts(apps, schema_editor):
    ViolationRule = apps.get_model('fines', 'ViolationRule')

    # Amounts are mapped to commonly enforced Maharashtra challan values
    # for first offense under MV Act revised penalties.
    updated_rules = [
        {
            'code': 'LINE_BREAKING',
            'name': 'Lane/Line Breaking',
            'default_description': 'Lane/line discipline violation (typical Maharashtra challan).',
            'fine_amount': 500,
        },
        {
            'code': 'RED_LIGHT',
            'name': 'Red Light Jump',
            'default_description': 'Crossed stop line or jumped red signal.',
            'fine_amount': 1000,
        },
        {
            'code': 'OVER_SPEEDING',
            'name': 'Over Speeding',
            'default_description': 'Vehicle speed exceeded notified speed limit.',
            'fine_amount': 1000,
        },
        {
            'code': 'WITHOUT_HELMET',
            'name': 'Without Helmet',
            'default_description': 'Rider or pillion was not wearing a helmet.',
            'fine_amount': 500,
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
            'default_description': 'Vehicle parked in no-parking/obstructive area.',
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
            'default_description': 'Missing mandatory document(s). Amount may apply per document.',
            'fine_amount': 500,
        },
    ]

    for rule in updated_rules:
        ViolationRule.objects.update_or_create(
            code=rule['code'],
            defaults={
                'name': rule['name'],
                'default_description': rule['default_description'],
                'fine_amount': rule['fine_amount'],
            },
        )


def noop_reverse(apps, schema_editor):
    # Keep data updates forward-only.
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('fines', '0003_seed_violation_rules'),
    ]

    operations = [
        migrations.RunPython(update_maharashtra_rule_amounts, noop_reverse),
    ]
