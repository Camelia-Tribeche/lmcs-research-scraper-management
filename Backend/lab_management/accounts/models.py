from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager

class Chercheur(models.Model):
    chercheur_id = models.AutoField(primary_key=True) 
    nom_complet = models.CharField(max_length=255, null=False)
    mail = models.CharField(max_length=255, blank=True, null=True)  
    tel = models.CharField(max_length=50, blank=True, null=True)
    diplome = models.CharField(max_length=100, blank=True, null=True)
    etablissement_origine = models.CharField(max_length=255, blank=True, null=True)
    qualite = models.CharField(max_length=100, blank=True, null=True)
    grade_recherche = models.CharField(max_length=100, blank=True, null=True)
    statut = models.CharField(max_length=100, blank=True, null=True)
    hindex = models.CharField(max_length=100, blank=True, null=True)
    equipe = models.CharField(max_length=100, blank=True, null=True)
    url_dblp = models.CharField(max_length=500, blank=True, null=True)
    url_scholar = models.CharField(max_length=500, blank=True, null=True)
    url_researchgate = models.CharField(max_length=500, blank=True, null=True)
    url_personnel = models.CharField(max_length=500, blank=True, null=True)

    class Meta:
        db_table = 'chercheur'

    def __str__(self):
        return self.nom_complet

class Publication(models.Model):
    publication_id = models.CharField(max_length=255, primary_key=True)
    chercheur_id = models.ForeignKey(Chercheur, on_delete=models.CASCADE, db_column='chercheur_id')
    titre_publication = models.CharField(max_length=1000, null=False)
    nombre_pages = models.CharField(max_length=255, blank=True, null=True)
    volume = models.CharField(max_length=100, blank=True, null=True)
    lien = models.CharField(max_length=500, blank=True, null=True)
    annee = models.CharField(max_length=255, blank=True, null=True)
    co_auteurs = models.TextField(blank=True, null=True)
    nombre_citations = models.CharField(max_length=255, blank=True, null=True)
    editeur = models.CharField(max_length=255, blank=True, null=True)
    numero_parution = models.CharField(max_length=100, blank=True, null=True)
    source_link = models.CharField(max_length=500, blank=True, null=True)
    pub_pdf = models.FileField(upload_to='publications_pdfs/', blank=True, null=True)


    class Meta:
        db_table = 'publication'

    def __str__(self):
        return self.titre_publication

class Conf_journal(models.Model):
    id = models.CharField(max_length=255, primary_key=True)
    pub_id = models.ForeignKey(Publication, on_delete=models.CASCADE, db_column='pub_id')
    nom = models.CharField(max_length=500)
    type = models.CharField(max_length=100, blank=True, null=True)
    thematique = models.CharField(max_length=255, blank=True, null=True)
    scope = models.TextField(blank=True, null=True)
    lieu = models.CharField(max_length=255, blank=True, null=True)
    periode = models.CharField(max_length=255, blank=True, null=True)
    periodicite = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        db_table = 'conf_journal'

    def __str__(self):
        return self.nom

class Classement(models.Model):
    class_id = models.CharField(max_length=255, primary_key=True)
    nom = models.CharField(max_length=255)
    type = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        db_table = 'classement'

    def __str__(self):
        return self.nom

from django.db import models

class Pub_classement(models.Model):
    pub_id = models.ForeignKey('Publication', on_delete=models.CASCADE, db_column='pub_id')
    class_id = models.ForeignKey('Classement', on_delete=models.CASCADE, db_column='class_id')
    classement = models.CharField(max_length=100)
    lien_classement = models.CharField(max_length=500, blank=True, null=True)

    class Meta:
        db_table = 'pub_classement'
        unique_together = (('pub_id', 'class_id'),)
        managed = True  #Tell Django not to manage the table schema , I CHANGEDIT TO TRUE 

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'directeur')
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(email, password, **extra_fields)

# Update in models.py - Fix the Utilisateur class methods

class Utilisateur(AbstractUser):
    ROLE_CHOICES = [
        ('directeur', 'Directeur'),
        ('administrateur', 'Administrateur'),
        ('assistant_niveau_1', 'Assistant Niveau 1'),
        ('assistant_niveau_2', 'Assistant Niveau 2'),
        ('chercheur', 'Chercheur'),
    ]
    
    username = None
    utilisateur_id = models.AutoField(primary_key=True)
    email = models.CharField(max_length=255, unique=True, null=False)
    password = models.CharField(max_length=255, null=False)
    num_tel = models.CharField(max_length=20, blank=True, null=True)
    chercheur_id = models.ForeignKey(Chercheur, on_delete=models.SET_NULL, blank=True, null=True, db_column='chercheur_id')
    role = models.CharField(max_length=50, choices=ROLE_CHOICES, null=False, blank=False)
    # photo de profile 
    photo = models.ImageField(upload_to='profile_photos/', blank=True, null=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    
    objects = CustomUserManager()
    
    class Meta:
        db_table = 'utilisateur'
    
    def __str__(self):
        return self.email
    
    def is_admin(self):
        return self.role == 'administrateur'
    
    def is_directeur(self):
        return self.role == 'directeur'
    
    def is_assistant(self):
        return self.role.startswith('assistant_niveau')
    
    def is_assistant_level_1(self):
        return self.role == 'assistant_niveau_1'
    
    def is_assistant_level_2(self):
        return self.role == 'assistant_niveau_2'
    
    def is_chercheur(self):
        return self.role == 'chercheur'
    
    def save(self, *args, **kwargs):
        # Remove the assistant level handling since it's now part of the role
        super().save(*args, **kwargs)

from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Task(models.Model):
    STATUS_CHOICES = [
        ('en_attente', 'En attente'),
        ('en_cours', 'En cours'),
        ('termine', 'Termine'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    deadline = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='en_attente')
    assigned_by = models.ForeignKey(User, related_name='tasks_assigned', on_delete=models.CASCADE)
    assigned_to = models.ForeignKey(User, related_name='tasks_received', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    est_supprime = models.BooleanField(default=False)
    def __str__(self):
        return self.title
    