# Testes de API, cobertura e autenticação JWT no Django Rest Framework

Este módulo aborda testes automatizados de uma API criada com Django Rest Framework. Os testes verificam respostas HTTP, dados retornados, filtros, autenticação JWT e autorização por proprietário da receita.

No projeto de receitas, `RecipeAPIv2Test` usa `APITestCase` e uma classe auxiliar para criar categorias, autores e receitas. O `RecipeAPIv2ViewSet` usa `JWTAuthentication`, permite leitura pública e exige autenticação para operações de criação.

---

## 312. Usando a classe `TestCase` (`APITestCase`) no Django Rest Framework

As APIs podem ser testadas com `rest_framework.test.APITestCase`, que funciona como o `TestCase` do Django e também fornece recursos específicos do DRF, como um cliente configurado para requisições HTTP.

```python
from rest_framework import test

from recipes.tests.test_recipe_base import RecipeMixing


class RecipeAPIv2Test(test.APITestCase, RecipeMixing):
    def test_example(self):
        self.assertTrue(True)
```

Os métodos `setUp`, `tearDown`, a criação de registros no banco e os métodos `assert*` já seguem o comportamento padrão dos testes do Django.

O `RecipeMixing` pode ficar separado da classe de teste para reutilizar a criação de dados:

```python
class RecipeAPIv2Test(test.APITestCase, RecipeMixing):
    pass
```

Esse padrão mantém cada teste pequeno e facilita a preparação de cenários com autores, categorias e receitas.

---

## 313. Execute um coverage completo

Coverage mede quais linhas do código foram executadas durante os testes. Ele ajuda a identificar branches, views, serializers, métodos e exceções que ainda não foram cobertos.

Instale o pacote, se necessário:

```bash
pip install coverage
```

Execute os testes por meio do Coverage:

```bash
coverage run --source='.' manage.py test
coverage report
coverage html
```

O relatório HTML pode ser consultado em `htmlcov/index.html`. Ele permite localizar linhas não executadas em cada módulo.

Para executar apenas os testes de uma aplicação:

```bash
coverage run --source=recipes manage.py test recipes
coverage report -m
```

Coverage não informa se os testes são corretos, apenas quais partes do código foram executadas. É preciso também verificar se os resultados estão sendo confirmados pelas assertivas.

---

## 314. Utilizando `self.client.get` (`GET`) para testar se a API retorna o código `200 OK`

O método `get()` envia uma requisição GET para uma URL e devolve um `Response` do DRF.

```python
from django.urls import reverse


def get_recipe_reverse_url(self, reverse_result=None):
    api_url = reverse_result or reverse("recipes:recipes_api-list")
    return api_url


def get_recipe_api_list(self, reverse_result=None):
    api_url = self.get_recipe_reverse_url(reverse_result)
    return self.client.get(api_url)


def test_recipe_api_list_returns_status_code_200(self):
    response = self.get_recipe_api_list()
    self.assertEqual(response.status_code, 200)
```

O teste utiliza o nome da rota com `reverse()`, evitando valores fixos no código e mantendo o teste consistente com as URLs do projeto.

Também é possível confirmar que o mesmo status foi produzido pela constante do DRF:

```python
from rest_framework import status

self.assertEqual(response.status_code, status.HTTP_200_OK)
```

---

## 315. Usando `response.data` para analisar a resposta retornada por `self.client`

`response.data` contém os dados estruturados já preparados pelo DRF, antes da resposta ser renderizada como JSON.

Quando a API usa paginação, a resposta pode ter este formato:

```python
{
    "count": 10,
    "next": "...",
    "previous": None,
    "results": [...]
}
```

Exemplo de teste com dados paginados:

```python
@patch(
    "recipes.views.api.RecipeAPIv2Pagination.page_size",
    new=6,
)
def test_recipe_api_loads_correct_number_of_recipes(self):
    self.make_recipe_in_batch(qtd=6)

    response = self.client.get(
        reverse("recipes:recipes_api-list") + "?page=1"
    )

    qtd_loaded = len(response.data.get("results"))
    self.assertEqual(qtd_loaded, 6)
```

O uso de `get("results")` evita depender diretamente de uma chave inexistente ou de uma estrutura não paginada. Também é possível testar informações individuais:

```python
self.assertIn("title", response.data["results"][0])
```

---

## 316. Testando se receitas não publicadas não serão exibidas

O `QuerySet` da view pode limitar os registros visíveis pela API:

```python
queryset = Recipe.objects.get_published()
```

No teste, criamos duas receitas e alteramos uma para não publicada:

```python
def test_recipe_api_list_do_not_show_not_published_recipes(self):
    recipes = self.make_recipe_in_batch(qtd=2)

    recipe_not_published = recipes[0]
    recipe_not_published.is_published = False
    recipe_not_published.save()

    response = self.get_recipe_api_list()

    self.assertEqual(len(response.data.get("results")), 1)
```

Esse teste precisa confirmar tanto a quantidade quanto o conteúdo dos resultados, pois uma resposta com a quantidade esperada poderia conter o registro errado.

Uma versão mais completa pode verificar o ID da receita não publicada:

```python
returned_ids = [
    recipe["id"]
    for recipe in response.data["results"]
]

self.assertNotIn(recipe_not_published.id, returned_ids)
```

---

## 317. Testando se podemos carregar receitas por `category_id`

Filtros podem ser implementados em `get_queryset()` usando os parâmetros da requisição:

```python
category_id = self.request.query_params.get("category_id", "")

if category_id.isnumeric():
    qs = qs.filter(category_id=category_id)
```

Para testar o filtro, criamos duas categorias e associamos as receitas à categoria desejada:

```python
@patch(
    "recipes.views.api.RecipeAPIv2Pagination.page_size",
    new=10,
)
def test_recipe_api_list_loads_recipes_by_category_id(self):
    category_wanted = self.make_category(name="WANTED_CATEGORY")
    category_not_wanted = self.make_category(
        name="NOT_WANTED_CATEGORY"
    )

    recipes = self.make_recipe_in_batch(qtd=10)

    for recipe in recipes:
        recipe.category = category_wanted
        recipe.save()

    recipes[0].category = category_not_wanted
    recipes[0].save()

    api_url = (
        reverse("recipes:recipes_api-list")
        + f"?category_id={category_wanted.id}"
    )
    response = self.get_recipe_api_list(reverse_result=api_url)

    self.assertEqual(len(response.data["results"]), 9)
```

O teste também deve confirmar que o retorno contém apenas receitas da categoria solicitada. Filtrar o banco é mais seguro do que filtrar os dados já renderizados no teste.

---

## 318. Testando se o usuário enviou o JWT para fazer `POST`

Quando uma API usa `IsAuthenticatedOrReadOnly`, usuários não autenticados podem enviar GET, mas não podem criar registros.

A view pode ter esta configuração:

```python
permission_classes = [IsAuthenticatedOrReadOnly]
authentication_classes = [JWTAuthentication]
```

Uma tentativa de POST sem token deve retornar `401 Unauthorized`:

```python
def test_recipe_api_list_user_must_send_jwt_token_to_create_recipe(self):
    api_url = self.get_recipe_reverse_url()
    response = self.client.post(api_url)

    self.assertEqual(
        response.status_code,
        status.HTTP_401_UNAUTHORIZED,
    )
```

O código `401` indica que não foi enviada uma credencial válida. O código `403` representa, em geral, uma credencial válida que não tem autorização para realizar aquela ação.

---

## 319. Criando um método para obter o JWT Access Token

O projeto usa `rest_framework_simplejwt`, portanto o endpoint de obtenção do token pode ser usado em cada teste.

Uma URL comum é configurada no projeto como:

```python
path(
    "api/token/",
    TokenObtainPairView.as_view(),
    name="token_obtain_pair",
),
```

No teste, o usuário é criado e o token é solicitado:

```python
from rest_framework_simplejwt.tokens import RefreshToken


def get_jwt_access_token(self, user):
    refresh = RefreshToken.for_user(user)
    return str(refresh.access_token)
```

Também é possível obter o token pela URL HTTP:

```python
def get_jwt_access_token_by_api(self, username, password):
    response = self.client.post(
        reverse("token_obtain_pair"),
        data={
            "username": username,
            "password": password,
        },
    )
    return response.data["access"]
```

Para testes unitários da API, `RefreshToken.for_user()` é rápido e não depende da view de autenticação. Para testar o fluxo completo de login, use o endpoint e envie usuário e senha.

---

## 320. Criando um teste logado com JWT

Depois de obter o access token, ele deve ser enviado no cabeçalho HTTP:

```text
Authorization: Bearer <access-token>
```

Exemplo em um teste DRF:

```python
def test_authenticated_user_can_create_recipe(self):
    author = self.make_author(
        username="author",
        password="a-secure-password",
    )
    access_token = self.get_jwt_access_token(author)

    self.client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {access_token}"
    )

    response = self.client.post(
        self.get_recipe_reverse_url(),
        data={
            "title": "Receita criada pelo teste",
            "description": "Descrição da receita",
            "preparation_time": 10,
            "preparation_time_unit": "Minutos",
            "servings": 2,
            "servings_unit": "Porções",
            "preparation_steps": "Prepare os ingredientes",
        },
    )

    self.assertEqual(
        response.status_code,
        status.HTTP_201_CREATED,
    )
```

`create()` da view deve associar o autor autenticado ao registro:

```python
serializer.save(author=request.user)
```

Isso evita aceitar o autor enviado pelo cliente sem validação.

---

## 321. Testando o método `PATCH` e o proprietário com JWT

O método `PATCH` modifica parcialmente uma receita. Antes de permitir a alteração, a view pode verificar se o usuário autenticado é o proprietário do objeto.

```python
class Is0wner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.author == request.user
```

Na view, essa permissão pode ser usada apenas para PATCH e DELETE:

```python
if self.request.method in ["PATCH", "DELETE"]:
    return [Is0wner()]
```

Teste do proprietário:

```python
def test_owner_can_patch_recipe(self):
    owner = self.make_author(username="owner")
    recipe = self.make_recipe(author_data={"username": "owner"})
    access_token = self.get_jwt_access_token(owner)

    self.client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {access_token}"
    )

    response = self.client.patch(
        reverse(
            "recipes:recipes_api-detail",
            kwargs={"pk": recipe.pk},
        ),
        data={"title": "Título atualizado"},
        format="json",
    )

    self.assertEqual(response.status_code, status.HTTP_200_OK)
```

Teste de outro usuário:

```python
def test_non_owner_cannot_patch_recipe(self):
    owner = self.make_author(username="owner")
    other_user = self.make_author(username="other")
    recipe = self.make_recipe(author_data={"username": "owner"})
    access_token = self.get_jwt_access_token(other_user)

    self.client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {access_token}"
    )

    response = self.client.patch(
        reverse(
            "recipes:recipes_api-detail",
            kwargs={"pk": recipe.pk},
        ),
        data={"title": "Alteração indevida"},
        format="json",
    )

    self.assertEqual(
        response.status_code,
        status.HTTP_403_FORBIDDEN,
    )
```

Sempre valide o usuário obtido pelo token, o objeto solicitado e o status HTTP esperado.

---

## 322. A importância dos testes e do coverage (`100%`, só?)

Testes garantem que uma funcionalidade continue funcionando após alterações no código. Coverage ajuda a observar se os testes percorreram as partes da aplicação, mas não substitui casos de teste bem definidos.

Cobrir 100% das linhas não significa que todos os cenários foram testados. Por exemplo, uma regra pode ser executada por um teste, mas não validada com todas as entradas possíveis.

Perguntas importantes ao revisar uma funcionalidade:

- o usuário não autenticado recebe o status correto;
- o usuário autenticado consegue executar uma operação permitida;
- o usuário que não é proprietário recebe `403`;
- dados inválidos são rejeitados;
- dados não publicados não aparecem na listagem;
- filtros e paginação retornam o conjunto correto;
- o registro criado ou alterado possui os valores esperados;
- exceções e validações são verificadas.

Uma boa estratégia combina:

- testes unitários para serializers e validações;
- testes de API para métodos HTTP e permissões;
- testes de integração com banco de dados e autenticação;
- testes funcionais para fluxos completos;
- relatório de coverage como indicador adicional.

Buscar apenas uma porcentagem alta pode levar a testes sem assertivas relevantes. Priorize cenários críticos, comportamentos observáveis e resultados mensuráveis.

---

## Conclusão

Os testes da API permitem verificar o comportamento completo das rotas e das regras da aplicação.

Ao longo deste módulo, você aprendeu que:

- `APITestCase` fornece os recursos do Django TestCase para testar APIs;
- `coverage` identifica linhas executadas durante os testes;
- `self.client.get()` pode verificar status e dados de respostas GET;
- `response.data` permite analisar a resposta estruturada paginada;
- receitas não publicadas podem ser excluídas do `QuerySet`;
- filtros por `category_id` precisam ser validados no banco;
- rotas protegidas rejeitam requisições sem JWT válido;
- access tokens podem ser obtidos por código ou pelo endpoint de login;
- `PATCH` precisa verificar tanto a autenticação quanto a propriedade do objeto;
- 100% de coverage não garante 100% de confiabilidade sem bons cenários de teste.