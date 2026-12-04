from django.core.exceptions import ValidationError
from utils.strings import is_positive_number
from utils.django_forms import add_attr
from collections import defaultdict
from recipes.models import Recipe
from django import forms


class AuthorsRecipeValidator:
    class Meta:
        model = Recipe
        fields = 'title', 'description', 'preparation_time', 'preparation_time_unit', \
                'servings', 'servings_unit', 'preparation_steps', 'cover'

    title = forms.CharField(
        required=True,
        label='Título',
        max_length=65,
        widget=forms.TextInput(attrs={
            'placeholder': 'Digite o título da receita',
        }),
        error_messages={
            'required': 'Digite o título da receita antes de enviar.',
        },
    )

    description = forms.CharField(
        required=True,
        label='Descrição',
        max_length=165,
        widget=forms.TextInput(attrs={
            'placeholder': 'Digite uma descrição para a receita',
        }),
        error_messages={
            'required': 'Digite uma descrição antes de enviar.',
        },
    )

    preparation_time = forms.IntegerField(
        required=True,
        label='Tempo de preparo',
        widget=forms.NumberInput(attrs={
            'placeholder': 'Informe o tempo de preparo',
        }),
        error_messages={
            'required': 'Informe o tempo de preparo antes de enviar.',
            'invalid': 'Informe um número válido para o tempo de preparo.',
        },
    )

    preparation_time_unit = forms.ChoiceField(
        required=True,
        label='Unidade do tempo de preparo',
        choices=(
            ('Minutos', 'Minutos'),
            ('Horas', 'Horas'),
        ),
    )

    servings = forms.IntegerField(
        required=True,
        label='Quantidade',
        widget=forms.NumberInput(attrs={
            'placeholder': 'Informe a quantidade',
        }),
        error_messages={
            'required': 'Informe a quantidade antes de enviar.',
            'invalid': 'Informe um número válido para a quantidade.',
        },
    )

    servings_unit = forms.ChoiceField(
        required=True,
        label='Unidade da quantidade',
        choices=(
            ('Porções', 'Porções'),
            ('Pedaços', 'Pedaços'),
            ('Pessoas', 'Pessoas'),
        ),
    )

    preparation_steps = forms.CharField(
        required=True,
        label='Modo de preparo',
        widget=forms.Textarea(attrs={
            'placeholder': 'Descreva o modo de preparo da receita',
            'class': 'span-2',
        }),
        error_messages={
            'required': 'Descreva o modo de preparo antes de enviar.',
        },
    )

    cover = forms.ImageField(
        required=True,
        label='Imagem de capa',
        widget=forms.FileInput(attrs={
            'class': 'span-2',
        }),
        error_messages={
            'required': 'Selecione uma imagem de capa antes de enviar.',
            'invalid_image': 'Envie um arquivo de imagem válido.',
        },
    )


    def __init__(self, data, errors=None, ErrorClass=None):
        self.errors = defaultdict(list) if errors is None else errors
        self.ErrorClass = ValidationError if ErrorClass is None else ErrorClass
        self.data = data
        self.clean()

    def clean(self, *args, **kwargs):
        self.clean_title()
        self.clean_description()
        self.clean_servings()
        self.clean_preparation_time()

        data = self.data
        title = data.get('title')
        description = data.get('description')

        # A comparação entre campos precisa ocorrer na validação geral do formulário.
        if title and description and title.casefold() == description.casefold():
            self.errors['title'].append('O título deve ser diferente da descrição.')
            self.errors['description'].append('A descrição deve ser diferente do título.')

        if self.errors:
            raise self.ErrorClass(dict(self.errors))


    def clean_title(self):
        title = self.data.get('title')
        if title and len(title) < 5:
            self.errors['title'].append('O título deve conter no mínimo 5 caracteres.')
        return title


    def clean_description(self):
        description = self.data.get('description')
        if description and len(description) < 5:
            self.errors['description'].append('A descrição deve conter no mínimo 5 caracteres.')
        return description


    def clean_preparation_time(self):
        field_name = 'preparation_time'
        field_value = self.data.get(field_name)
        if not is_positive_number(field_value):
            self.errors[field_name].append('O tempo de preparo deve ser um número positivo.')
        return field_value


    def clean_servings(self):
        field_name = 'servings'
        field_value = self.data.get(field_name)
        if not is_positive_number(field_value):
            self.errors[field_name].append('A quantidade deve ser um número positivo.')
        return field_value