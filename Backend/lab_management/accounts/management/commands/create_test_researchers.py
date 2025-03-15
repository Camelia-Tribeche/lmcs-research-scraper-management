from django.core.management.base import BaseCommand
from accounts.models import Chercheur

class Command(BaseCommand):
    help = "Create test researchers"
    
    def handle(self, *args, **kwargs):
        # Create test researchers
        test_researchers = [
            {"chercheur_id": "RES001", "nom_complet": "Alice Researcher", "qualite": "Chercheur", "statut": "Actif", "equipe": "Intelligence Artificielle"},
            {"chercheur_id": "RES002", "nom_complet": "Bob Researcher", "qualite": "Enseignant-Chercheur", "statut": "Actif", "equipe": "Sécurité Informatique"},
            {"chercheur_id": "RES003", "nom_complet": "Carol Researcher", "qualite": "Chercheur", "statut": "Actif", "equipe": "Data Science"},
            {"chercheur_id": "RES004", "nom_complet": "David Researcher", "qualite": "Chercheur", "statut": "Inactif", "equipe": "Intelligence Artificielle"},
        ]
        
        for researcher_data in test_researchers:
            try:
                researcher, created = Chercheur.objects.get_or_create(
                    chercheur_id=researcher_data["chercheur_id"],
                    defaults={
                        "nom_complet": researcher_data["nom_complet"],
                        "qualite": researcher_data["qualite"],
                        "statut": researcher_data["statut"],
                        "equipe": researcher_data.get("equipe", "")
                    }
                )
                
                if created:
                    self.stdout.write(self.style.SUCCESS(f"Researcher {researcher.chercheur_id} created successfully"))
                else:
                    self.stdout.write(self.style.WARNING(f"Researcher {researcher.chercheur_id} already exists"))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Failed to create researcher {researcher_data['chercheur_id']}: {str(e)}"))
        
        self.stdout.write(self.style.SUCCESS(f"Total researchers in database: {Chercheur.objects.count()}"))