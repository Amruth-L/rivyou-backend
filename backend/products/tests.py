from django.test import TestCase
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from rest_framework import status
from products.models import Product

class SearchRankingTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpassword123')
        
        self.client = APIClient()
        response = self.client.post('/api/auth/login', {'username': 'testuser', 'password': 'testpassword123'})
        self.token = response.data['token']
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + self.token)
        
        Product.objects.create(
            id=1,
            product_name="iPhone 15 Pro",
            product_description="Flagship smartphone",
            category="Smartphones",
            tags=["5g", "camera", "smartphone"]
        )
        Product.objects.create(
            id=2,
            product_name="Galaxy S24",
            product_description="Android phone",
            category="Smartphones",
            tags=["5g", "battery"]
        )
        Product.objects.create(
            id=3,
            product_name="Fast Charger",
            product_description="Fast USB-C charger",
            category="Chargers",
            tags=["fast-charging", "smartphone"]
        )
        Product.objects.create(
            id=4,
            product_name="Clear Case",
            product_description="Protects your smartphone",
            category="Back Covers",
            tags=["case", "clear"]
        )
        
    def test_search_smartphone_ranking(self):
        response = self.client.get('/api/products/search?q=smartphone')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        results = response.data['results']
        
        self.assertEqual(len(results), 4)
        
        self.assertEqual(results[0]['id'], 1)
        self.assertEqual(results[1]['id'], 2)
        self.assertEqual(results[2]['id'], 3)
        self.assertEqual(results[3]['id'], 4)
        
        self.assertEqual(results[0]['rank_reason'], "Category match")
        self.assertTrue("Tag match" in results[2]['rank_reason'])
        self.assertEqual(results[3]['rank_reason'], "Description/Name match")

    def test_search_case_insensitivity(self):
        response = self.client.get('/api/products/search?q=SMARTPHONE')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 4)
