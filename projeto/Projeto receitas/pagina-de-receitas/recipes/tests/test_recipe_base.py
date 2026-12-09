from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse, resolve
from PIL import Image
from recipes import views
from recipes.models import Category, Recipe, User


class RecipeMixing:
    def make_category(self, name='Category'):
        return Category.objects.create(name=name)

    def make_author(
        self,
        first_name='user',
        last_name='name',
        username='username',
        password='123456',
        email='username@email.com',
    ):
        return User.objects.create_user(
            first_name=first_name,
            last_name=last_name,
            username=username,
            password=password,
            email=email,
        )

    def make_recipe(
        self,
        category_data=None,
        author_data=None,
        title='Recipe Title',
        description='Recipe Description',
        slug='recipe-slug-default-values',
        preparation_time=10,
        preparation_time_unit='Minutos',
        servings=5,
        servings_unit='Porções',
        preparation_steps='Recipe Preparation Steps',
        preparation_steps_is_html=False,
        is_published=True,
    ):
        if category_data is None:
            category_data = {}

        if author_data is None:
            author_data = {}

        image_buffer = BytesIO()
        Image.new('RGB', (1, 1)).save(image_buffer, format='JPEG')
        cover = SimpleUploadedFile(
            name='cover.jpg',
            content=image_buffer.getvalue(),
            content_type='image/jpeg',
        )

        return Recipe.objects.create(
            category=self.make_category(**category_data),
            author=self.make_author(**author_data),
            title=title,
            description=description,
            slug=slug,
            preparation_time=preparation_time,
            preparation_time_unit=preparation_time_unit,
            servings=servings,
            servings_unit=servings_unit,
            preparation_steps=preparation_steps,
            preparation_steps_is_html=preparation_steps_is_html,
            is_published=is_published,
            cover=cover,
        )
        
    def make_recipe_in_batch(self, qtd=None, count=None):
        if count is not None:
            qtd = count
        if qtd is None:
            qtd = 10
        recipes = []
        for i in range(qtd):
            kwargs = {
                'title': 'Recipe title {i}',
                'slug': f'r{i}',
                'author_data': {'username': f'u{i}'}}
            recipe = self.make_recipe(**kwargs) 
            recipes.append(recipe)
        return recipes


class RecipeTestBase(TestCase, RecipeMixing):
    def setUp(self):
        return super().setUp()
