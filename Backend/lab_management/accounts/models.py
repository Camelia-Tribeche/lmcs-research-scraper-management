from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager

class Chercheur(models.Model):
    QUALITE_CHOICES = [
        ('Enseignant-Chercheur', 'Enseignant-Chercheur'),
        ('Chercheur', 'Chercheur'),
        ('Doctorant', 'Doctorant'),
    ]
    
    GRADE_CHOICES = [
        ('Attaché de recherche', 'Attaché de recherche'),
        ('Chargé de recherche', 'Chargé de recherche'),
        ('Directeur de recherche', 'Directeur de recherche'),
    ]
    
    STATUT_CHOICES = [
        ('Actif', 'Actif'),
        ('Non actif', 'Non actif'),
    ]
    
    chercheur_id = models.CharField(max_length=50, primary_key=True)  # Matricule ESI
    nom_complet = models.CharField(max_length=100)
    email = models.EmailField(max_length=100, blank=True, null=True)
    tel = models.CharField(max_length=20, blank=True, null=True)
    diplome = models.CharField(max_length=100, blank=True, null=True)
    etablissement_origine = models.CharField(max_length=100, blank=True, null=True)
    qualite = models.CharField(max_length=20, choices=QUALITE_CHOICES)
    grade_recherche = models.CharField(max_length=30, choices=GRADE_CHOICES, blank=True, null=True)
    statut = models.CharField(max_length=10, choices=STATUT_CHOICES, default='Actif')
    hindex = models.IntegerField(blank=True, null=True)
    equipe = models.CharField(max_length=100, blank=True, null=True)
    url_dblp = models.URLField(max_length=255, blank=True, null=True)
    url_google_scholar = models.URLField(max_length=255, blank=True, null=True)
    url_researchgate = models.URLField(max_length=255, blank=True, null=True)
    url_personnel = models.URLField(max_length=255, blank=True, null=True)
    class Meta:
     db_table = 'chercheur'  



    def __str__(self):
        return f"{self.chercheur_id} - {self.nom_complet}"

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
        extra_fields.setdefault('role', 'administrateur')
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        
        return self.create_user(email, password, **extra_fields)

class Utilisateur(AbstractUser):
    ROLE_CHOICES = [
        ('administrateur', 'Administrateur'),
        ('chercheur', 'Chercheur'),
        ('assistant', 'Assistant'),
        ('directeur', 'Directeur'),
        ('etranger', 'Personne étrangère au labo'),
    ]
    
    username = None
    email = models.EmailField(max_length=100, unique=True)
    num_tel = models.CharField(max_length=20, blank=True, null=True)
    chercheur = models.OneToOneField(Chercheur, on_delete=models.SET_NULL, blank=True, null=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='etranger')
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    class Meta:
      db_table = 'utilisateur'  # Lowercase is recommended

    objects = CustomUserManager()
    
    def __str__(self):
        return self.email
    
    def is_admin(self):
        return self.role == 'administrateur'
    
    def is_directeur(self):
        return self.role == 'directeur'
    
    def is_assistant(self):
        return self.role == 'assistant'
    
    def is_chercheur(self):
        return self.role == 'chercheur'
    
    def is_etranger(self):
        return self.role == 'etranger'

class Publication(models.Model):
    publication_id = models.CharField(max_length=50, unique=True)  # acronyme
    chercheur = models.ForeignKey(Chercheur, on_delete=models.CASCADE)
    titre_publication = models.TextField()
    nombre_pages = models.IntegerField(blank=True, null=True)
    volumes = models.CharField(max_length=50, blank=True, null=True)
    lien = models.URLField(max_length=255, blank=True, null=True)
    annee = models.IntegerField()
    class Meta:
     db_table = 'publication'  # Lowercase is recommended

    class Meta:
        unique_together = ('publication_id', 'chercheur', 'annee')
    
    def __str__(self):
        return f"{self.publication_id} - {self.titre_publication}"

class Chercheur_Publication(models.Model):
    chercheur = models.ForeignKey(Chercheur, on_delete=models.CASCADE)
    publication = models.ForeignKey(Publication, on_delete=models.CASCADE)
    annee = models.IntegerField()
    class Meta:
      db_table = 'chercheur_publication'  # Lowercase is recommended

    class Meta:
        unique_together = ('chercheur', 'publication', 'annee')
    
    def __str__(self):
        return f"{self.chercheur.nom_complet} - {self.publication.titre_publication}"

class Conf_Journal(models.Model):
    TYPE_CHOICES = [
        ('conférence', 'Conférence'),
        ('journal', 'Journal'),
        ('autres', 'Autres'),
    ]
    
    PERIODICITE_CHOICES = [
        ('Annuel', 'Annuel'),
        ('Biannuel', 'Biannuel'),
        ('autre', 'Autre'),
    ]
    class Meta:
      db_table = 'conf_jounal'  # Lowercase is recommended

    publication_id = models.CharField(max_length=50)  # acronyme
    venue_id = models.CharField(max_length=50, primary_key=True)  # Acronyme
    nom = models.CharField(max_length=100)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    thematique = models.CharField(max_length=100, blank=True, null=True)
    scope = models.TextField(blank=True, null=True)
    lieu = models.CharField(max_length=100, blank=True, null=True)
    date_debut = models.DateField(blank=True, null=True)
    date_fin = models.DateField(blank=True, null=True)
    periodicite = models.CharField(max_length=20, choices=PERIODICITE_CHOICES, default='Annuel')
    
    def __str__(self):
        return f"{self.venue_id} - {self.nom}"

class Classement(models.Model):
    NOM_CHOICES = [
        ('CORE', 'CORE'),
        ('Scimago', 'Scimago'),
        ('DGRSDT', 'DGRSDT'),
        ('Qualis', 'Qualis'),
        ('autres', 'Autres'),
    ]
    
    TYPE_CHOICES = [
        ('Conférence', 'Conférence'),
        ('Journal', 'Journal'),
    ]
    class Meta:
      db_table = 'classement'  # Lowercase is recommended

    class_id = models.AutoField(primary_key=True)
    nom = models.CharField(max_length=20, choices=NOM_CHOICES)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    
    def __str__(self):
        return f"{self.nom} - {self.type}"

class Pub_Classement(models.Model):
    pub = models.ForeignKey(Publication, on_delete=models.CASCADE, related_name='classements')
    class_id = models.ForeignKey(Classement, on_delete=models.CASCADE, related_name='publications')
    classement = models.CharField(max_length=10)  # A, B, etc.
    lien_classement = models.URLField(max_length=255, blank=True, null=True)
    class Meta:
     db_table = 'pub_classement'  # Lowercase is recommended

    class Meta:
        unique_together = ('pub', 'class_id')
    
    def __str__(self):
        return f"{self.pub.publication_id} - {self.class_id.nom}: {self.classement}"