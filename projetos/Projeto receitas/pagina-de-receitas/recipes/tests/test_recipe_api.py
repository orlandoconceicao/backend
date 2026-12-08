from recipes.tests.test_recipe_base import RecipeMixing
from rest_framework import test
from django.urls import reverse


class RecipeAPIv2Test(test.APITestCase, RecipeMixing):
    def test_recipe_api_list_returns_status_code_200(self):
        api_url = reverse('recipes:recipes_api-list')
        response = self.client.get(api_url)
        self.assertEqual(response.status_code, 200)