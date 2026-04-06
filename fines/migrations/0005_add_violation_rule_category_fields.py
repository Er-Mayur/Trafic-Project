from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('fines', '0004_update_maharashtra_rto_amounts'),
    ]

    operations = [
        migrations.AddField(
            model_name='violationrule',
            name='category',
            field=models.CharField(
                choices=[
                    ('TWO_WHEELER', 'Two-Wheelers (2W)'),
                    ('FOUR_WHEELER', 'Four-Wheelers (4W)'),
                    ('DOCUMENT', 'Document-related Violations'),
                    ('SIGNAL_ROAD', 'Signal & Road Rule Violations'),
                    ('SAFETY', 'Safety-related Violations'),
                ],
                default='SIGNAL_ROAD',
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name='violationrule',
            name='legal_section',
            field=models.CharField(blank=True, max_length=50),
        ),
        migrations.AddField(
            model_name='violationrule',
            name='penalty_note',
            field=models.CharField(blank=True, max_length=255),
        ),
    ]
