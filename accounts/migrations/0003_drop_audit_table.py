"""Drop the admin action log of the removed `audit` app (decision D8, P1 of piani/13-1-pulizia.md).

Django does not drop the table of an app removed from the project: this migration does it, if the
table is there, and forgets the app's applied migrations. Going backwards does nothing.
"""

from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0002_user_anonymized_at"),
    ]

    operations = [
        migrations.RunSQL(
            sql=[
                "DROP TABLE IF EXISTS audit_actionlog;",
                "DELETE FROM django_migrations WHERE app = 'audit';",
            ],
            reverse_sql=migrations.RunSQL.noop,
        ),
    ]
