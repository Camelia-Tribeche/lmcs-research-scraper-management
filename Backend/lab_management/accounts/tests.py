from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from accounts.models import Utilisateur, Chercheur, Publication, Conf_Journal, Classement
import json

class UtilisateurModelTest(TestCase):
    def setUp(self):
        # Create test user
        self.user = Utilisateur.objects.create_user(
            email='test@example.com',
            password='testpassword123',
            first_name='Test',
            last_name='User',
            role='chercheur'
        )

    def test_user_creation(self):
        self.assertEqual(self.user.email, 'test@example.com')
        self.assertEqual(self.user.first_name, 'Test')
        self.assertEqual(self.user.role, 'chercheur')
        self.assertTrue(self.user.is_chercheur())
        self.assertFalse(self.user.is_admin())

class ChercheurModelTest(TestCase):
    def setUp(self):
        # Create test researcher
        self.chercheur = Chercheur.objects.create(
            chercheur_id='RES001',
            nom_complet='Test Researcher',
            qualite='Chercheur',
            statut='Actif',
            equipe='Intelligence Artificielle'
        )

    def test_chercheur_creation(self):
        self.assertEqual(self.chercheur.chercheur_id, 'RES001')
        self.assertEqual(self.chercheur.nom_complet, 'Test Researcher')
        self.assertEqual(self.chercheur.equipe, 'Intelligence Artificielle')
        self.assertEqual(str(self.chercheur), 'RES001 - Test Researcher')

class APIAuthTest(APITestCase):
    def setUp(self):
        # Create test user
        self.user = Utilisateur.objects.create_user(
            email='api@example.com',
            password='apipassword123',
            first_name='API',
            last_name='User',
            role='administrateur'
        )
        
        # Setup API client
        self.client = APIClient()
        
    def test_login_and_token(self):
        # Test user login and token generation
        url = reverse('token_obtain_pair')
        response = self.client.post(url, {
            'email': 'api@example.com',
            'password': 'apipassword123'
        }, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue('access' in response.data)
        self.assertTrue('refresh' in response.data)
        
        # Use token for authenticated request
        token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        
        # Test API access
        url = reverse('user_list')
        response = self.client.get(url, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

class ChercheurAPITest(APITestCase):
    def setUp(self):
        # Create test admin user
        self.admin_user = Utilisateur.objects.create_user(
            email='admin@example.com',
            password='adminpassword123',
            role='administrateur'
        )
        
        # Create test researcher
        self.chercheur = Chercheur.objects.create(
            chercheur_id='RES002',
            nom_complet='API Researcher',
            qualite='Chercheur',
            statut='Actif'
        )
        
        # Setup client
        self.client = APIClient()
        self.client.force_authenticate(user=self.admin_user)
        
    def test_chercheur_list(self):
        url = reverse('chercheur_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        
    def test_chercheur_create(self):
        url = reverse('chercheur_create')
        data = {
            'chercheur_id': 'RES003',
            'nom_complet': 'New Researcher',
            'qualite': 'Enseignant-Chercheur',
            'statut': 'Actif',
            'equipe': 'Sécurité Informatique'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Verify researcher was created
        new_chercheur = Chercheur.objects.get(chercheur_id='RES003')
        self.assertEqual(new_chercheur.nom_complet, 'New Researcher')
        self.assertEqual(new_chercheur.equipe, 'Sécurité Informatique')

class PublicationAPITest(APITestCase):
    def setUp(self):
        # Create test researcher
        self.chercheur = Chercheur.objects.create(
            chercheur_id='RES004',
            nom_complet='Publication Researcher',
            qualite='Chercheur',
            statut='Actif'
        )
        
        # Create test publication
        self.publication = Publication.objects.create(
            publication_id='PUB001',
            chercheur=self.chercheur,
            titre_publication='Test Publication',
            annee=2023
        )
        
        # Create test director user
        self.director = Utilisateur.objects.create_user(
            email='director@example.com',
            password='directorpassword123',
            role='directeur'
        )
        
        # Setup client
        self.client = APIClient()
        self.client.force_authenticate(user=self.director)
    
    def test_publication_list(self):
        url = reverse('publication-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
    
    def test_publication_create(self):
        url = reverse('publication-list')
        data = {
            'publication_id': 'PUB002',
            'chercheur': self.chercheur.chercheur_id,
            'titre_publication': 'New Publication',
            'annee': 2024
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Verify publication was created
        new_pub = Publication.objects.get(publication_id='PUB002')
        self.assertEqual(new_pub.titre_publication, 'New Publication')
        self.assertEqual(new_pub.annee, 2024)

class PermissionTest(APITestCase):
    def setUp(self):
        # Create users with different roles
        self.admin = Utilisateur.objects.create_user(
            email='admin@example.com',
            password='adminpass123',
            role='administrateur'
        )
        
        self.researcher = Utilisateur.objects.create_user(
            email='researcher@example.com',
            password='researcherpass123',
            role='chercheur'
        )
        
        self.assistant = Utilisateur.objects.create_user(
            email='assistant@example.com',
            password='assistantpass123',
            role='assistant'
        )
        
        self.stranger = Utilisateur.objects.create_user(
            email='stranger@example.com',
            password='strangerpass123',
            role='etranger'
        )
        
        # Create test researcher
        self.chercheur = Chercheur.objects.create(
            chercheur_id='RES005',
            nom_complet='Permission Test',
            qualite='Chercheur',
            statut='Actif'
        )
        
        # Setup client
        self.client = APIClient()
    
    def test_admin_permissions(self):
        self.client.force_authenticate(user=self.admin)
        
        # Admin should be able to list users
        url = reverse('user_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Admin should be able to create researchers
        url = reverse('chercheur_create')
        data = {
            'chercheur_id': 'RES006',
            'nom_complet': 'New Permission Test',
            'qualite': 'Chercheur', 
            'statut': 'Actif'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_researcher_permissions(self):
        self.client.force_authenticate(user=self.researcher)
        
        # Researcher should not be able to create users
        url = reverse('user_create')
        data = {
            'email': 'new@example.com',
            'password': 'newpass123',
            'first_name': 'New',
            'last_name': 'User',
            'role': 'chercheur'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_stranger_permissions(self):
        self.client.force_authenticate(user=self.stranger)
        
        # Stranger should be able to view public researcher data
        url = reverse('chercheur_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Stranger should not be able to create researchers
        url = reverse('chercheur_create')
        data = {
            'chercheur_id': 'RES007',
            'nom_complet': 'Stranger Test',
            'qualite': 'Chercheur',
            'statut': 'Actif'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)