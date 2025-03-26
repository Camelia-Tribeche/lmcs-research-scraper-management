
from django.core.management.base import BaseCommand
from accounts.models import Utilisateur

class Command(BaseCommand):
    help = "Create test users"

    def handle(self, *args, **kwargs):
        test_users = [
            {"email": "admin@example.com", "password": "adminpass", "role": "administrateur"},
            {"email": "chercheur@example.com", "password": "chercheurpass", "role": "chercheur"},
            {"email": "assistant1@example.com", "password": "assistant1pass", "role": "assistant_niveau_1"},
            {"email": "assistant2@example.com", "password": "assistant2pass", "role": "assistant_niveau_2"},
        ]

        for user_data in test_users:
            user, created = Utilisateur.objects.get_or_create(email=user_data["email"])
            if created:
                user.set_password(user_data["password"])
                user.role = user_data["role"]
                user.save()
                self.stdout.write(self.style.SUCCESS(f"User {user.email} created successfully"))
            else:
                self.stdout.write(self.style.WARNING(f"User {user.email} already exists"))

