from rest_framework import serializers
from .models import Utilisateur, Chercheur, Publication, Conf_journal, Classement, Pub_classement 

class ChercheurSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chercheur
        fields = '__all__'
    
    def validate_chercheur_id(self, value):
        """
        Validate the chercheur_id field.
        """
        # If this is an update (instance exists), skip this validation
        if self.instance and self.instance.chercheur_id == value:
            return value
            
        # Check if a chercheur with this ID already exists
        if Chercheur.objects.filter(chercheur_id=value).exists():
            raise serializers.ValidationError("A researcher with this ID already exists.")
            
        return value
class UtilisateurSerializer(serializers.ModelSerializer):
    chercheur_details = ChercheurSerializer(source='chercheur_id', read_only=True)
    password = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = Utilisateur
        fields = ('utilisateur_id', 'email', 'first_name', 'last_name', 'num_tel', 'role', 
                 'chercheur_id', 'chercheur_details', 'password','photo','is_active')
    
    def validate_role(self, value):
        """Validate that the role is not 'etranger'"""
        if value == 'etranger':
            raise serializers.ValidationError("Le rôle 'etranger' n'est pas autorisé.")
        return value
    
    def validate(self, data):
        """Validate that role is provided"""
        if 'role' not in data or not data['role']:
            raise serializers.ValidationError({"role": "Ce champ est obligatoire."})
        return data
class PublicationSerializer(serializers.ModelSerializer):
    pub_pdf = serializers.FileField(required=False)
    chercheur_nom = serializers.CharField(source='chercheur_id.nom_complet', read_only=True)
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

class PubClassementSerializer(serializers.ModelSerializer):
    classement_nom = serializers.CharField(source='class_id.nom', read_only=True)

    class Meta:
        model = Pub_classement
        fields = [field.name for field in Pub_classement._meta.fields] + ['classement_nom']

