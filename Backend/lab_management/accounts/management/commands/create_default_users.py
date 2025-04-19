from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

class Command(BaseCommand):
    help = 'Creates default admin and director accounts'

    def handle(self, *args, **kwargs):
        User = get_user_model()
        
        # Check if admin exists
        if not User.objects.filter(email='admin@example.com').exists():
            admin = User.objects.create_user(
                email='admin@example.com',
                password='admin_password',
                role='administrateur',
                is_staff=True
            )
            self.stdout.write(self.style.SUCCESS('Admin user created'))
        else:
            self.stdout.write(self.style.WARNING('Admin user already exists'))
        
        # Check if director exists
        if not User.objects.filter(email='directeur@example.com').exists():
            director = User.objects.create_superuser(
                email='directeur@example.com',
                password='directeur_password',
                role='directeur'
            )
            self.stdout.write(self.style.SUCCESS('Director user created')) 
        else:
            self.stdout.write(self.style.WARNING('Director user already exists'))