from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Utilisateur, Chercheur

from django import forms
from .models import Publication

class PublicationForm(forms.ModelForm):
    pub_pdf = forms.FileField(required=True, help_text="Please upload the publication PDF.")
    
    class Meta:
        model = Publication
        fields = '__all__'
    
    def clean_pub_pdf(self):
        # Get the uploaded file
        pub_pdf = self.cleaned_data.get('pub_pdf')
        
        # Check the file extension
        if pub_pdf:
            # Check file extension
            if not pub_pdf.name.lower().endswith('.pdf'):
                raise forms.ValidationError("Le fichier doit être un PDF.")
            
            # Optionally, you can check the file's content type
            if pub_pdf.content_type != 'application/pdf':
                raise forms.ValidationError("Le fichier doit être au format PDF.")
        
        return pub_pdf

class UserRegistrationForm(UserCreationForm):
    chercheur_id = forms.CharField(max_length=50, required=False, help_text="ID du chercheur si applicable")
    
    class Meta:
        model = Utilisateur
        fields = ('email', 'first_name', 'last_name', 'num_tel', 'role', 'chercheur_id', 'password1', 'password2')
    
    def __init__(self, *args, **kwargs):
        self.is_admin_or_director = kwargs.pop('is_admin_or_director', False)
        super(UserRegistrationForm, self).__init__(*args, **kwargs)
        # Only admin and director can set roles
        if self.is_admin_or_director:
            self.fields['role'].disabled = False
        else:
            self.fields['role'].disabled = True
            self.fields['role'].initial = 'etranger'
    
    def clean_chercheur_id(self):
        chercheur_id = self.cleaned_data.get('chercheur_id')
        if chercheur_id:
            try:
                Chercheur.objects.get(chercheur_id=chercheur_id)
            except Chercheur.DoesNotExist:
                raise forms.ValidationError("Ce chercheur n'existe pas.")
        return chercheur_id

class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = Utilisateur
        fields = ('email', 'first_name', 'last_name', 'num_tel', 'role')
    
    def __init__(self, *args, **kwargs):
        super(UserUpdateForm, self).__init__(*args, **kwargs)
        # Only admin and director can change roles
        user = kwargs.get('instance')
        if not user or not user.is_admin() and not user.is_directeur():
            self.fields['role'].disabled = True

class ChercheurForm(forms.ModelForm):
    chercheur_id = forms.IntegerField(
        required=True, 
        help_text="ID du chercheur (doit être unique)"
    )
    
    class Meta:
        model = Chercheur
        fields = '__all__'
        widgets = {
            'equipe': forms.Select(choices=[
                ('Intelligence Artificielle', 'Intelligence Artificielle'),
                ('Sécurité Informatique', 'Sécurité Informatique'),
                ('Réseau', 'Réseau'),
                ('Big Data', 'Big Data'),
                ('Systèmes Embarqués', 'Systèmes Embarqués'),
            ])
        }
        
    def clean_chercheur_id(self):
        chercheur_id = self.cleaned_data.get('chercheur_id')
        # Skip validation if this is an update and ID hasn't changed
        if self.instance and self.instance.pk == chercheur_id:
            return chercheur_id
            
        # Check if a researcher with this ID already exists
        if Chercheur.objects.filter(chercheur_id=chercheur_id).exists():
            raise forms.ValidationError("Un chercheur avec cet ID existe déjà.")
        return chercheur_id
class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = Utilisateur
        fields = ('email', 'first_name', 'last_name', 'num_tel', 'role')
    
    def __init__(self, *args, **kwargs):
        super(UserUpdateForm, self).__init__(*args, **kwargs)
        # Only admin and director can change roles
        user = kwargs.get('instance')
        if not user or not user.is_admin() and not user.is_directeur():
            self.fields['role'].disabled = True

