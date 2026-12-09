# CORS e variáveis de ambiente no Django REST Framework

Este módulo explica como permitir que uma aplicação web em outra origem acesse uma API Django REST Framework (DRF), como configurar essa permissão com `django-cors-headers` e como manter configurações fora do código usando variáveis de ambiente.

---

## 323. O que é CORS (Cross-Origin Resource Sharing) e como funciona no DRF

CORS é um mecanismo implementado pelos navegadores para controlar requisições feitas por uma página a um servidor de outra origem. Uma origem é a combinação de esquema, host e porta. Por exemplo, `http://localhost:3000` e `http://localhost:8000` são origens diferentes, mesmo que estejam no mesmo computador.

Quando o frontend e a API estão em origens diferentes, o navegador verifica se a resposta permite que a origem do frontend a leia. A API informa isso por cabeçalhos HTTP, como:

```http
Access-Control-Allow-Origin: https://app.exemplo.com
```

Para algumas requisições, o navegador envia antes uma requisição de verificação chamada *preflight*, usando o método `OPTIONS`. Isso costuma acontecer quando são usados métodos como `PUT` ou `PATCH`, cabeçalhos personalizados ou `Content-Type: application/json`. A API precisa responder à verificação autorizando a origem, o método e os cabeçalhos necessários.

CORS é uma política aplicada pelo navegador, não um mecanismo de autenticação ou autorização da API. Um cliente como `curl`, outro servidor ou um script pode enviar a requisição sem aplicar as restrições CORS do navegador. A API ainda precisa validar autenticação, permissões e dados em cada endpoint.

Também não confunda CORS com `CSRF_TRUSTED_ORIGINS`:

- `CORS_ALLOWED_ORIGINS` permite que JavaScript de determinadas origens leia respostas da API;
- `CSRF_TRUSTED_ORIGINS` define origens confiáveis para a proteção CSRF do Django.

Uma configuração não substitui a outra. Se a API usa cookies ou sessões, a proteção CSRF continua necessária.

---

## 324. Usando `django-cors-headers` com o Django REST Framework

O pacote `django-cors-headers` adiciona os cabeçalhos CORS às respostas do Django e trata as requisições de preflight. Instale-o no ambiente do projeto:

```bash
pip install django-cors-headers
```

Adicione o app e o middleware às configurações do Django. O middleware deve ficar antes de `CommonMiddleware` para que possa tratar as respostas adequadamente:

```python
INSTALLED_APPS = [
    # ...
    "corsheaders",
    # ...
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    # ...
]
```

Autorize explicitamente as origens dos frontends que precisam acessar a API:

```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "https://app.exemplo.com",
]
```

Inclua o esquema (`http` ou `https`) e, quando aplicável, a porta. Não inclua caminhos como `/api/`, pois a configuração recebe origens, não URLs de endpoints.

Por padrão, evite liberar todas as origens. `CORS_ALLOW_ALL_ORIGINS = True` amplia o acesso e raramente é necessário. Além disso, não combine uma origem curinga (`*`) com credenciais. Para enviar cookies ou credenciais do navegador, configure origens explícitas e habilite a opção apenas se esse fluxo for necessário:

```python
CORS_ALLOW_CREDENTIALS = True
```

O frontend também precisa solicitar o envio de credenciais. Mesmo assim, autenticação e permissões da API devem ser configuradas separadamente. Para tokens JWT enviados no cabeçalho `Authorization`, não é necessário habilitar cookies apenas por usar autenticação.

Restringir os caminhos da API também pode ser útil:

```python
CORS_URLS_REGEX = r"^/api/.*$"
```

Depois de alterar as configurações, reinicie o servidor e teste a chamada a partir do navegador na origem autorizada. Se ainda houver erro, verifique a origem exata, incluindo protocolo e porta, a posição do middleware e a resposta da requisição `OPTIONS`. Não use `CORS` como substituto para uma resposta correta de autenticação ou autorização.

---

## 325. Usando variáveis de ambiente em `.env` com `python-dotenv`

Configurações como chaves, credenciais e diferenças entre desenvolvimento e produção não devem ficar fixas no código. Variáveis de ambiente permitem fornecer esses valores ao processo Django sem alterar os módulos da aplicação.

O pacote `python-dotenv` lê um arquivo `.env` local e disponibiliza os valores em `os.environ`. No projeto, a dependência já está declarada no `requirements.txt`. Uma configuração pode carregar o arquivo a partir da raiz do projeto:

```python
from pathlib import Path
import os

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")

SECRET_KEY = os.environ.get("SECRET_KEY")
DEBUG = os.environ.get("DEBUG") == "1"
```

Um arquivo `.env` de desenvolvimento pode conter valores locais:

```dotenv
SECRET_KEY=chave-local-de-desenvolvimento
DEBUG=1
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:3000
```

Converta valores de texto em seus tipos e formatos esperados na configuração. Por exemplo, `os.environ` sempre retorna strings; listas podem ser separadas por vírgulas:

```python
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get(
        "CORS_ALLOWED_ORIGINS",
        "",
    ).split(",")
    if origin.strip()
]
```

Não versione o `.env`, pois ele pode conter segredos. Adicione-o ao `.gitignore` e disponibilize um `.env.example` sem valores secretos para documentar os nomes das variáveis necessárias. Em produção, prefira configurar as variáveis no ambiente de execução ou no serviço de gerenciamento de segredos da plataforma. Não use uma chave padrão insegura como fallback em produção; a aplicação deve falhar claramente se uma configuração obrigatória estiver ausente.

`load_dotenv()` é conveniente durante o desenvolvimento, mas não é obrigatório em produção quando o ambiente já injeta as variáveis. A localização do arquivo também importa: informar `BASE_DIR / ".env"` torna explícito qual arquivo será carregado e evita depender do diretório de trabalho atual.

---

## Conclusão

Ao conectar um frontend separado a uma API Django, é importante distinguir a política do navegador das regras de segurança da aplicação:

- CORS controla quais origens podem ler respostas no navegador;
- `django-cors-headers` centraliza a configuração de CORS no Django;
- origens autorizadas devem ser explícitas, especialmente quando há credenciais;
- preflight usa `OPTIONS` e precisa receber uma resposta válida;
- CORS não substitui autenticação, permissões nem proteção CSRF;
- variáveis de ambiente separam configurações do código;
- arquivos `.env` com segredos não devem ser enviados ao Git.
