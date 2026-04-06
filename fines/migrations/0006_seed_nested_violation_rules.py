from django.db import migrations


def seed_nested_rules(apps, schema_editor):
    ViolationRule = apps.get_model('fines', 'ViolationRule')

    rules = [
        {
            'code': 'WITHOUT_HELMET_2W',
            'category': 'TWO_WHEELER',
            'name': 'Riding without helmet',
            'default_description': 'Two-wheeler rider without helmet.',
            'fine_amount': 1000,
            'legal_section': 'Sec 194D',
            'penalty_note': 'License suspension may apply.',
        },
        {
            'code': 'TRIPLE_RIDING_2W',
            'category': 'TWO_WHEELER',
            'name': 'Triple riding',
            'default_description': 'More than two persons riding on two-wheeler.',
            'fine_amount': 1000,
            'legal_section': 'Sec 128/177',
            'penalty_note': '',
        },
        {
            'code': 'NO_REAR_VIEW_MIRROR_2W',
            'category': 'TWO_WHEELER',
            'name': 'No rear-view mirror',
            'default_description': 'Required rear-view mirror missing on two-wheeler.',
            'fine_amount': 500,
            'legal_section': '',
            'penalty_note': '',
        },
        {
            'code': 'DANGEROUS_RIDING_STUNTS_2W',
            'category': 'TWO_WHEELER',
            'name': 'Dangerous riding/stunts',
            'default_description': 'Dangerous riding or stunt behavior on road.',
            'fine_amount': 5000,
            'legal_section': 'Sec 184',
            'penalty_note': '',
        },
        {
            'code': 'NO_SEAT_BELT_4W',
            'category': 'FOUR_WHEELER',
            'name': 'Not wearing seat belt',
            'default_description': 'Driver or front passenger not wearing seat belt.',
            'fine_amount': 1000,
            'legal_section': 'Sec 194B',
            'penalty_note': '',
        },
        {
            'code': 'MOBILE_DRIVING_4W',
            'category': 'FOUR_WHEELER',
            'name': 'Using mobile while driving',
            'default_description': 'Using handheld mobile phone while driving.',
            'fine_amount': 5000,
            'legal_section': 'Sec 184',
            'penalty_note': '',
        },
        {
            'code': 'DANGEROUS_DRIVING_4W',
            'category': 'FOUR_WHEELER',
            'name': 'Dangerous driving',
            'default_description': 'Rash or dangerous driving endangering others.',
            'fine_amount': 5000,
            'legal_section': '',
            'penalty_note': '',
        },
        {
            'code': 'DRUNK_DRIVING_4W',
            'category': 'FOUR_WHEELER',
            'name': 'Drunk driving',
            'default_description': 'Driving under influence of alcohol.',
            'fine_amount': 10000,
            'legal_section': 'Sec 185',
            'penalty_note': 'Possible jail may apply.',
        },
        {
            'code': 'NO_LICENSE_DOC',
            'category': 'DOCUMENT',
            'name': 'Driving without license',
            'default_description': 'Driving without valid driving license.',
            'fine_amount': 5000,
            'legal_section': 'Sec 181',
            'penalty_note': '',
        },
        {
            'code': 'NO_RC_DOC',
            'category': 'DOCUMENT',
            'name': 'No RC (Registration Certificate)',
            'default_description': 'Registration Certificate not available.',
            'fine_amount': 5000,
            'legal_section': '',
            'penalty_note': '',
        },
        {
            'code': 'NO_INSURANCE_DOC',
            'category': 'DOCUMENT',
            'name': 'No insurance',
            'default_description': 'Valid vehicle insurance not available.',
            'fine_amount': 2000,
            'legal_section': 'Sec 196',
            'penalty_note': '',
        },
        {
            'code': 'NO_PUC_DOC',
            'category': 'DOCUMENT',
            'name': 'No PUC (Pollution Certificate)',
            'default_description': 'Valid PUC certificate not available.',
            'fine_amount': 1000,
            'legal_section': 'Sec 190(2)',
            'penalty_note': '',
        },
        {
            'code': 'EXPIRED_DOCUMENTS_DOC',
            'category': 'DOCUMENT',
            'name': 'Expired documents',
            'default_description': 'One or more required documents are expired.',
            'fine_amount': 5000,
            'legal_section': '',
            'penalty_note': 'Same as missing documents.',
        },
        {
            'code': 'RED_LIGHT_JUMP_SIGNAL',
            'category': 'SIGNAL_ROAD',
            'name': 'Jumping red light',
            'default_description': 'Crossed stop line or jumped red signal.',
            'fine_amount': 1000,
            'legal_section': 'Sec 184',
            'penalty_note': 'May vary up to Rs. 5000.',
        },
        {
            'code': 'WRONG_SIDE_DRIVING_SIGNAL',
            'category': 'SIGNAL_ROAD',
            'name': 'Wrong-side driving',
            'default_description': 'Driving on wrong side of the road.',
            'fine_amount': 5000,
            'legal_section': '',
            'penalty_note': '',
        },
        {
            'code': 'IMPROPER_PARKING_SIGNAL',
            'category': 'SIGNAL_ROAD',
            'name': 'Improper parking',
            'default_description': 'Improper or obstructive parking.',
            'fine_amount': 500,
            'legal_section': '',
            'penalty_note': 'May vary up to Rs. 1000.',
        },
        {
            'code': 'BLOCKING_ZEBRA_CROSSING_SIGNAL',
            'category': 'SIGNAL_ROAD',
            'name': 'Blocking zebra crossing',
            'default_description': 'Vehicle stopped or parked on zebra crossing.',
            'fine_amount': 500,
            'legal_section': '',
            'penalty_note': '',
        },
        {
            'code': 'NO_WAY_TO_EMERGENCY_SIGNAL',
            'category': 'SIGNAL_ROAD',
            'name': 'Not giving way to emergency vehicles',
            'default_description': 'Failed to give way to ambulance/fire/police emergency vehicle.',
            'fine_amount': 10000,
            'legal_section': '',
            'penalty_note': '',
        },
        {
            'code': 'PILLION_WITHOUT_HELMET_SAFETY',
            'category': 'SAFETY',
            'name': 'Pillion rider without helmet',
            'default_description': 'Pillion rider without helmet on two-wheeler.',
            'fine_amount': 1000,
            'legal_section': '',
            'penalty_note': '',
        },
        {
            'code': 'OVERLOADING_VEHICLE_SAFETY',
            'category': 'SAFETY',
            'name': 'Overloading vehicle',
            'default_description': 'Vehicle overloaded beyond permissible limit.',
            'fine_amount': 2000,
            'legal_section': '',
            'penalty_note': 'Additional Rs. 1000 per extra ton.',
        },
        {
            'code': 'CHILD_WITHOUT_SAFETY_GEAR_SAFETY',
            'category': 'SAFETY',
            'name': 'Child without safety gear',
            'default_description': 'Child passenger without required safety gear.',
            'fine_amount': 1000,
            'legal_section': '',
            'penalty_note': 'License suspension may apply.',
        },
        {
            'code': 'REAR_PASSENGER_NO_SEAT_BELT_SAFETY',
            'category': 'SAFETY',
            'name': 'No seat belt for rear passenger',
            'default_description': 'Rear passenger not wearing seat belt.',
            'fine_amount': 1000,
            'legal_section': '',
            'penalty_note': '',
        },
    ]

    for rule in rules:
        ViolationRule.objects.update_or_create(
            code=rule['code'],
            defaults={
                'category': rule['category'],
                'name': rule['name'],
                'default_description': rule['default_description'],
                'fine_amount': rule['fine_amount'],
                'legal_section': rule['legal_section'],
                'penalty_note': rule['penalty_note'],
            },
        )

    valid_codes = [rule['code'] for rule in rules]
    ViolationRule.objects.exclude(code__in=valid_codes).delete()


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('fines', '0005_add_violation_rule_category_fields'),
    ]

    operations = [
        migrations.RunPython(seed_nested_rules, noop_reverse),
    ]
