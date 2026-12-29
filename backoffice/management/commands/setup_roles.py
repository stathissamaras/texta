"""Φτιάχνει τον ρόλο «Διοίκηση» και, αν ζητηθεί, έναν χρήστη με αυτόν.

    python manage.py setup_roles
    python manage.py setup_roles --email onoma@example.com

Τρέχει ξανά όποτε προστίθενται μοντέλα, για να πάρει ο ρόλος τα νέα δικαιώματα.
"""

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email

ROLE = "Διοίκηση"
APPS = ("backoffice", "sitecontent", "textapp")

# Κάθε κατηγορία έχει δικό της template: νέα ή σβησμένη κατηγορία βγάζει 404
EXCLUDED = ("add_category", "delete_category")


class Command(BaseCommand):
    help = "Δημιουργεί ή ενημερώνει τον ρόλο Διοίκηση του backoffice."

    def add_arguments(self, parser):
        parser.add_argument("--email", help="Email χρήστη που θα πάρει τον ρόλο")

    def handle(self, *args, **options):
        permissions = Permission.objects.filter(
            content_type__app_label__in=APPS
        ).exclude(codename__in=EXCLUDED)
        group, _created = Group.objects.get_or_create(name=ROLE)
        group.permissions.set(permissions)
        self.stdout.write(self.style.SUCCESS(f"{ROLE}: {permissions.count()} δικαιώματα"))

        if options["email"]:
            self.add_user(options["email"].strip().lower(), group)

    def add_user(self, email, group):
        try:
            validate_email(email)
        except ValidationError as exc:
            raise CommandError(f"Μη έγκυρο email: {email}") from exc

        User = get_user_model()
        user = User.objects.filter(email__iexact=email).first()
        if user is None:
            # Χωρίς συνθηματικό: συνδέεται με κωδικό στο email και authenticator
            user = User.objects.create_user(username=email, email=email)
        user.groups.add(group)
        self.stdout.write(self.style.SUCCESS(f"Ο χρήστης {email} έχει τον ρόλο {ROLE}"))