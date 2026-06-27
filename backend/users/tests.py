from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status

class AuthTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username='existinguser', password='password123', email='test@test.com')

    def test_registration(self):
        data = {
            'username': 'newuser',
            'email': 'newuser@test.com',
            'password': 'strongpassword123'
        }
        response = self.client.post('/api/auth/register', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('token', response.data)
        
    def test_login(self):
        data = {
            'username': 'existinguser',
            'password': 'password123'
        }
        response = self.client.post('/api/auth/login', data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('token', response.data)
        self.assertIn('user', response.data)
        
    def test_login_invalid_credentials(self):
        data = {
            'username': 'existinguser',
            'password': 'wrongpassword'
        }
        response = self.client.post('/api/auth/login', data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
