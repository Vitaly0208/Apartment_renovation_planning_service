from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction
from django.db.migrations.recorder import MigrationRecorder


class Command(BaseCommand):
    help = "Adopt legacy users on an existing SQLite database before migrate."

    def handle(self, *args, **options):
        if connection.vendor != "sqlite":
            raise CommandError("This upgrade command supports SQLite only.")
        recorder = MigrationRecorder(connection)
        applied = recorder.applied_migrations()
        if ("accounts", "0001_initial") in applied:
            self.stdout.write("Account migration already recorded.")
            return
        if ("auth", "0012_alter_user_first_name_max_length") not in applied:
            if "auth_user" in connection.introspection.table_names():
                raise CommandError("Complete the legacy auth migrations on PR13 first.")
            self.stdout.write("No legacy auth table. Run migrate.")
            return
        required = {"auth_user", "auth_user_groups", "auth_user_user_permissions"}
        if not required <= set(connection.introspection.table_names()):
            raise CommandError("Legacy auth tables are incomplete.")
        with transaction.atomic(), connection.cursor() as cursor:
            cursor.execute("SELECT id, app_label FROM django_content_type "
                           "WHERE model = 'user' AND app_label IN ('auth', 'accounts')")
            types = {label: pk for pk, label in cursor.fetchall()}
            if "accounts" in types:
                raise CommandError("Account content type already exists.")
            if "auth" in types:
                cursor.execute(
                    "UPDATE django_content_type SET app_label = 'accounts' "
                    "WHERE id = %s",
                    [types["auth"]],
                )
            recorder.record_applied("accounts", "0001_initial")
        self.stdout.write("Existing users and permissions retained. Run migrate.")
