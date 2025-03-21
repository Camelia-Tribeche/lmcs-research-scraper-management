from rest_framework import serializers
from .models import Utilisateur, Chercheur, Publication, Conf_journal, Classement

class ChercheurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chercheur
        fields = '__all__'

class UtilisateurSerializer(serializers.ModelSerializer):
    chercheur_details = ChercheurSerializer(source='chercheur_id', read_only=True)
    
    class Meta:
        model = Utilisateur
        fields = ('utilisateur_id', 'email', 'first_name', 'last_name', 'num_tel', 'role', 
                 'chercheur_id', 'chercheur_details')
        extra_kwargs = {
            'password': {'write_only': True}
        }

class PublicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Publication
        fields = '__all__'

class ConfJournalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conf_journal
        fields = '__all__'

class ClassementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Classement
        fields = '__all__'