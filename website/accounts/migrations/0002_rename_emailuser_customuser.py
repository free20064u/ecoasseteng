from django.db import migrations


def rename_existing_table(apps, schema_editor):
    table_names = schema_editor.connection.introspection.table_names()
    renames = (
        ('accounts_emailuser', 'accounts_customuser'),
        ('accounts_emailuser_groups', 'accounts_customuser_groups'),
        ('accounts_emailuser_user_permissions', 'accounts_customuser_user_permissions'),
    )
    with schema_editor.connection.cursor() as cursor:
        for old_name, new_name in renames:
            if old_name in table_names and new_name not in table_names:
                cursor.execute(
                    f'ALTER TABLE {old_name} RENAME TO {new_name}'
                )


def reverse_table_rename(apps, schema_editor):
    table_names = schema_editor.connection.introspection.table_names()
    renames = (
        ('accounts_customuser', 'accounts_emailuser'),
        ('accounts_customuser_groups', 'accounts_emailuser_groups'),
        ('accounts_customuser_user_permissions', 'accounts_emailuser_user_permissions'),
    )
    with schema_editor.connection.cursor() as cursor:
        for old_name, new_name in renames:
            if old_name in table_names and new_name not in table_names:
                cursor.execute(
                    f'ALTER TABLE {old_name} RENAME TO {new_name}'
                )


class Migration(migrations.Migration):
    dependencies = [
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(
            rename_existing_table,
            reverse_table_rename,
        ),
    ]
