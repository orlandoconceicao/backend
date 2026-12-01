# Arquivos e imagens no Django

Este módulo aborda o armazenamento e o gerenciamento de imagens enviadas pelos usuários em uma aplicação Django.

No projeto de receitas, a imagem de capa é representada pelo campo `cover` do model `Recipe`. Esse campo usa `ImageField`, `MEDIA_ROOT` e `MEDIA_URL` para separar os arquivos enviados do código-fonte e permitir que os arquivos sejam exibidos pelos templates.

---

## 271. O que vamos fazer nessa seção?

Nesta seção, vamos configurar o fluxo completo das imagens de capa das receitas:

- cadastrar uma imagem com o model e o formulário;
- definir o diretório físico e a URL pública dos arquivos;
- evitar que arquivos sejam exibidos ou enviados incorretamente;
- apagar arquivos que deixaram de ser utilizados;
- redimensionar imagens grandes antes de armazená-las.

O `ImageField` guarda no banco o caminho do arquivo enviado, não o conteúdo binário da imagem. O arquivo em si é armazenado em `MEDIA_ROOT`.

```python
cover = models.ImageField(
    upload_to="recipes/covers/%Y/%m/%d/",
)
```

O diretório `upload_to` organiza as imagens pela data e evita concentrar todos os arquivos em uma única pasta.

### Configuração de mídia

```python
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
```

Em desenvolvimento, o Django pode servir os arquivos configurando as URLs:

```python
from django.conf import settings
from django.conf.urls.static import static

urlpatterns += static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT,
)
```

Em produção, o ideal é servir os arquivos de mídia pelo servidor web, como Nginx, ou por um armazenamento de arquivos externo.

---

## 272. Apagando arquivos de cover assim que o objeto de `Recipe` for apagado

Ao apagar uma receita com `recipe.delete()`, o Django remove o registro do banco, mas não remove automaticamente o arquivo associado ao `ImageField`.

Para limpar o arquivo, podemos usar o sinal `post_delete`. Ele é executado depois que o objeto deixa de existir no banco.

```python
import os

from django.db.models.signals import post_delete
from django.dispatch import receiver

from .models import Recipe


@receiver(post_delete, sender=Recipe)
def delete_recipe_cover(sender, instance, *args, **kwargs):
    if instance.cover:
        instance.cover.delete(save=False)
```

Com `save=False`, o método `delete()` remove o arquivo sem tentar salvar novamente o objeto `Recipe`, pois o registro já foi apagado.

O sinal deve ser registrado ao iniciar a aplicação. Em um app Django, isso pode ser feito no método `ready()` do `AppConfig`.

```python
class RecipesConfig(AppConfig):
    name = "recipes"

    def ready(self):
        import recipes.signals  # noqa
```

Essa limpeza evita acumular imagens órfãs no diretório de mídia.

---

## 273. Apagando imagens antigas de maneira condicional caso a `Recipe` seja atualizada

Quando uma receita é editada e recebe uma nova capa, o arquivo antigo não deve permanecer sem uso.

O sinal `pre_save` permite consultar o registro antes de a alteração ser gravada:

```python
from django.db.models.signals import pre_save
from django.dispatch import receiver

from .models import Recipe


@receiver(pre_save, sender=Recipe)
def delete_old_recipe_cover(sender, instance, *args, **kwargs):
    if not instance.pk:
        return

    try:
        old_instance = Recipe.objects.get(pk=instance.pk)
    except Recipe.DoesNotExist:
        return

    old_cover = old_instance.cover
    new_cover = instance.cover

    if old_cover and old_cover != new_cover:
        old_cover.delete(save=False)
```

A comparação deve ser feita apenas quando o objeto já existe no banco. Na criação de uma nova receita, não há imagem antiga para remover.

Também é importante verificar se o novo nome foi realmente alterado. Apagar a imagem antiga durante qualquer edição poderia remover o único arquivo ainda referenciado pela receita.

---

## 274. `signals.py` pode gerar erros nos testes (correção)

Os sinais podem ser executados em cenários que os testes não preveem, especialmente quando objetos são criados, atualizados ou excluídos fora do fluxo normal da aplicação.

Problemas comuns incluem:

- acessar `instance.cover` quando o campo está vazio;
- executar consultas em objetos que ainda não possuem chave primária;
- usar `MEDIA_ROOT` real em testes;
- apagar um arquivo que já foi removido;
- comparar objetos antes de uma nova imagem ter sido realmente definida.

O sinal deve sempre tratar os dados com cautela:

```python
@receiver(post_delete, sender=Recipe)
def delete_recipe_cover(sender, instance, **kwargs):
    cover = getattr(instance, "cover", None)

    if cover:
        cover.delete(save=False)
```

Nos testes que manipulam arquivos, use `override_settings(MEDIA_ROOT=...)` e um diretório temporário:

```python
from django.test import override_settings
from tempfile import TemporaryDirectory


with TemporaryDirectory() as media_root:
    with override_settings(MEDIA_ROOT=media_root):
        response = client.post("/nova-receita/", data)
```

Isso mantém os arquivos de teste fora da pasta real de mídia e garante que os testes não alterem arquivos do projeto ou da máquina local.

---

## 275. Redimensionando imagens no `save()` do Model com o Pillow

Imagens enviadas podem ser maiores do que o necessário para exibição no site. Para reduzir tamanho e consumo de armazenamento, o Pillow pode processar o arquivo no método `save()` do model.

Exemplo básico:

```python
import os

from django.conf import settings
from PIL import Image


def save(self, *args, **kwargs):
    super().save(*args, **kwargs)

    if self.cover:
        cover_path = os.path.join(settings.MEDIA_ROOT, self.cover.name)

        with Image.open(cover_path) as image:
            image = image.convert("RGB")
            image.thumbnail((840, 840))
            image.save(cover_path, optimize=True, quality=70)

    return self
```

`thumbnail()` cria uma versão proporcional à largura e altura máximas informadas. Ele não distorce a imagem e não aumenta imagens menores do que os limites definidos.

A conversão para RGB é útil quando o arquivo precisa ser salvo em formatos que não suportam transparência ou outros modos de cor.

Alguns cuidados são necessários:

- o processamento pode ser feito apenas depois que o arquivo foi salvo;
- a imagem precisa ser fechada após o processamento;
- arquivos SVG ou outros formatos não suportados pelo Pillow precisam ser validados;
- a compressão pode alterar a qualidade visual;
- o redimensionamento deve ocorrer em um local adequado à carga da aplicação.

Em aplicações com muitos uploads, o processamento assíncrono por tarefas em segundo plano pode ser uma alternativa melhor.

---

## 276. Corrigindo a ordem do método `save()` do Model

A ordem das operações em `save()` é importante. É necessário salvar o model antes de localizar o caminho físico da imagem, pois o nome final do arquivo só é criado pelo storage durante o processo de persistência.

Um fluxo correto é:

1. criar o slug, se necessário;
2. chamar `super().save()` para persistir o model e salvar o arquivo enviado;
3. abrir a imagem pelo caminho correspondente ao `MEDIA_ROOT`;
4. redimensionar e substituir o arquivo.

Exemplo:

```python
def save(self, *args, **kwargs):
    if not self.slug:
        self.slug = slugify(self.title)

    super().save(*args, **kwargs)

    if self.cover:
        path = os.path.join(settings.MEDIA_ROOT, self.cover.name)

        with Image.open(path) as image:
            image = image.convert("RGB")
            image.thumbnail((840, 840))
            image.save(path, optimize=True, quality=70)

    return self
```

Não é necessário chamar `super().save()` novamente apenas para atualizar o arquivo físico: o campo continua apontando para o mesmo nome de arquivo. Uma segunda chamada ao método pode gerar processamento repetido e deve ser evitada.

---

## Conclusão

Ao trabalhar com imagens no Django, é importante separar responsabilidades:

- `ImageField` representa o arquivo relacionado ao model;
- `MEDIA_ROOT` define onde os arquivos são armazenados;
- `MEDIA_URL` define a URL usada pelos templates;
- `post_delete` remove a imagem quando a receita é apagada;
- `pre_save` permite remover uma imagem antiga quando ela é substituída;
- testes devem usar diretórios temporários e `MEDIA_ROOT` isolado;
- Pillow pode redimensionar e comprimir imagens enviadas;
- o método `save()` deve respeitar a ordem em que o model e o arquivo são persistidos.
