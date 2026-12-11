from django.db import migrations


def create_managers(apps, schema_editor):
    alias = schema_editor.connection.alias
    content_type, _ = apps.get_model("contenttypes", "ContentType").objects.using(
        alias).get_or_create(app_label="estimates", model="estimate")
    permission, _ = apps.get_model("auth", "Permission").objects.using(alias).get_or_create(
        content_type=content_type, codename="view_statistics",
        defaults={"name": "Может просматривать общую статистику смет"},
    )
    group, _ = apps.get_model("auth", "Group").objects.using(alias).get_or_create(
        name="Менеджеры смет")
    group.permissions.add(permission)


class Migration(migrations.Migration):
    dependencies = [("estimates", "0005_alter_estimate_options_estimate_owner")]
    operations = [migrations.RunPython(create_managers, migrations.RunPython.noop)]
