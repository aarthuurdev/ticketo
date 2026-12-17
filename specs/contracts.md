# Ticketo — Contratos (backend)

Este documento define o que o backend oferece: models, regras de negócio, forms e rotas. As páginas que consomem essas rotas estão em [interfaces.md](interfaces.md).

Convenção: código (models, campos, views, nomes de rota) em inglês; textos exibidos ao usuário e caminhos de URL em português.

---

## 1. Configuração (`core/settings.py`)

| Configuração          | Valor                                                                 |
| --------------------- | --------------------------------------------------------------------- |
| `INSTALLED_APPS`      | apps padrão **sem** `django.contrib.admin` + `accounts`, `tickets`    |
| `DATABASES`           | PostgreSQL, com a conexão lida de variáveis de ambiente (ver abaixo)  |
| `SECRET_KEY`          | `os.environ.get("DJANGO_SECRET_KEY", "<chave de desenvolvimento>")`   |
| `DEBUG`               | `os.environ.get("DJANGO_DEBUG", "1") == "1"`                          |
| `LANGUAGE_CODE`       | `"pt-br"`                                                             |
| `TIME_ZONE`           | `"America/Sao_Paulo"`                                                 |
| `TEMPLATES["DIRS"]`   | `[BASE_DIR / "templates"]`                                            |
| `STATICFILES_DIRS`    | `[BASE_DIR / "static"]`                                               |
| `LOGIN_URL`           | `"login"`                                                             |
| `LOGIN_REDIRECT_URL`  | `"tickets:list"`                                                      |
| `LOGOUT_REDIRECT_URL` | `"login"`                                                             |

Usa o model `User` padrão do Django (`django.contrib.auth.models.User`). Não há model de usuário customizado.

O Django Admin não é usado: `django.contrib.admin` sai de `INSTALLED_APPS`, a rota `admin/` não existe e os arquivos `admin.py` criados pelo `startapp` são apagados.

### 1.1 Banco de dados (PostgreSQL)

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("POSTGRES_DB", "ticketo"),
        "USER": os.environ.get("POSTGRES_USER", "ticketo"),
        "PASSWORD": os.environ.get("POSTGRES_PASSWORD", "ticketo"),
        "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
        "PORT": os.environ.get("POSTGRES_PORT", "5432"),
    }
}
```

- Driver: `psycopg[binary]` (psycopg 3).
- Em desenvolvimento o banco roda pelo `compose.yml` na raiz: um serviço `db` com a imagem `postgres:17`, as variáveis `POSTGRES_DB`, `POSTGRES_USER` e `POSTGRES_PASSWORD`, a porta `5432` publicada e um volume nomeado para os dados.
- O Docker Compose lê o arquivo `.env` (copiado de `.env.example`). Os valores padrão do `settings.py` são os mesmos do `.env.example`, então em desenvolvimento não é preciso exportar nada para o Django. Se mudar o `.env`, exporte as mesmas variáveis no terminal antes de rodar o Django.
- `.env` nunca vai para o git; `.env.example` vai.

---

## 2. Models (`tickets/models.py`)

### 2.1 `Category`

| Campo  | Tipo                       | Regras        |
| ------ | -------------------------- | ------------- |
| `name` | `CharField(max_length=50)` | `unique=True` |

- `Meta.ordering = ["name"]`
- `__str__` → `name`
- Gerenciada pelos atendentes na tela de categorias (ver [§3.6](#36-categorias)). Carga inicial via `tickets/fixtures/categories.json` (Acesso, Hardware, Software, Rede, Outros).

### 2.2 `Ticket`

| Campo         | Tipo                          | Regras                                                                             |
| ------------- | ----------------------------- | ---------------------------------------------------------------------------------- |
| `title`       | `CharField(max_length=120)`   | obrigatório                                                                        |
| `description` | `TextField`                   | obrigatório                                                                        |
| `category`    | `ForeignKey(Category)`        | `on_delete=PROTECT`, `related_name="tickets"`                                      |
| `priority`    | `CharField(choices=Priority)` | default `Priority.MEDIUM`                                                          |
| `status`      | `CharField(choices=Status)`   | default `Status.OPEN`                                                              |
| `requester`   | `ForeignKey(User)`            | `on_delete=CASCADE`, `related_name="requested_tickets"`                            |
| `assignee`    | `ForeignKey(User)`            | `on_delete=SET_NULL`, `null=True`, `blank=True`, `related_name="assigned_tickets"` |
| `created_at`  | `DateTimeField`               | `auto_now_add=True`                                                                |
| `updated_at`  | `DateTimeField`               | `auto_now=True`                                                                    |

Choices (classes internas com `models.TextChoices`):

```python
class Status(models.TextChoices):
    OPEN = "open", "Aberto"
    IN_PROGRESS = "in_progress", "Em andamento"
    RESOLVED = "resolved", "Resolvido"
    CLOSED = "closed", "Fechado"

class Priority(models.TextChoices):
    LOW = "low", "Baixa"
    MEDIUM = "medium", "Média"
    HIGH = "high", "Alta"
```

- `Meta.ordering = ["-created_at"]`
- `__str__` → `f"#{self.pk} {self.title}"`
- `get_absolute_url()` → `reverse("tickets:detail", args=[self.pk])`

**Invariante:** `status == OPEN` se e somente se `assignee is None`. Toda mudança de status deve preservar isso.

### 2.3 `Comment`

| Campo        | Tipo                 | Regras                                         |
| ------------ | -------------------- | ---------------------------------------------- |
| `ticket`     | `ForeignKey(Ticket)` | `on_delete=CASCADE`, `related_name="comments"` |
| `author`     | `ForeignKey(User)`   | `on_delete=CASCADE`                            |
| `body`       | `TextField`          | obrigatório                                    |
| `created_at` | `DateTimeField`      | `auto_now_add=True`                            |

- `Meta.ordering = ["created_at"]` (conversa em ordem cronológica)

### 2.4 `User` (padrão do Django)

Campos usados pelo app: `username`, `email`, `password`, `is_staff` (atendente), `is_active` (conta ativa), `date_joined`, `last_login`.

- Usuários **nunca são excluídos**: `Ticket.requester` usa `CASCADE` e apagaria os chamados. Para tirar o acesso de alguém, desative a conta (`is_active=False`); o `ModelBackend` já recusa o login de contas inativas.
- `is_superuser` não tem papel no app. Só existe porque o primeiro atendente é criado com `createsuperuser`.

---

## 3. Regras de negócio

As regras de chamado ficam no model `Ticket` (e no seu QuerySet), não nas views. As views só chamam esses métodos. Assim cada regra existe em um lugar só e pode ser conferida no `python manage.py shell`.

### 3.1 Visibilidade

`TicketQuerySet.visible_to(user)`, exposto como `Ticket.objects.visible_to(user)`:

- Atendente (`user.is_staff`) → todos os chamados.
- Solicitante → apenas `requester=user`.

Toda view que busca um chamado por `pk` parte de `visible_to(request.user)`. Chamado fora desse queryset responde **404** (não revela que existe).

### 3.2 Permissões por ação

| Método no model             | Retorna `True` quando                                 |
| --------------------------- | ----------------------------------------------------- |
| `can_edit(user)`            | `user == requester` e `status == OPEN`                |
| `can_comment(user)`         | usuário vê o chamado e `status != CLOSED`             |
| `can_assign(user)`          | `user.is_staff` e `status == OPEN`                    |
| `allowed_transitions(user)` | lista de status de destino permitidos (tabela abaixo) |

### 3.3 Regras de status

| De            | Para          | Quem pode                                    | Efeito extra      |
| ------------- | ------------- | -------------------------------------------- | ----------------- |
| `open`        | `in_progress` | atendente, pela ação **assumir**             | `assignee = user` |
| `in_progress` | `resolved`    | o atendente responsável (`user == assignee`) | —                 |
| `resolved`    | `closed`      | o solicitante                                | —                 |
| `resolved`    | `open`        | o solicitante (reabrir)                      | `assignee = None` |
| `closed`      | —             | ninguém                                      | estado final      |

Métodos:

- `assign_to(user)`: valida `can_assign(user)`, define `assignee` e `status = IN_PROGRESS`, salva.
- `change_status(user, new_status)`: valida `new_status in allowed_transitions(user)`, aplica o efeito extra, salva.
- Se a validação falhar, os dois levantam `django.core.exceptions.PermissionDenied`.

### 3.4 Área do atendente

As telas de usuários e de categorias são só para atendentes.

- CBVs usam um mixin comum, `StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin)`, com `test_func` retornando `self.request.user.is_staff`. Fica em `accounts/mixins.py` e é reaproveitado pelo app `tickets`.
- A FBV de excluir categoria usa `@login_required` + `@require_POST` e levanta `PermissionDenied` se `not request.user.is_staff`. (Não use `@user_passes_test`: ele redireciona para o login em vez de responder 403.)
- Anônimo → redirect para o login. Logado sem `is_staff` → **403**, em GET e em POST.

### 3.5 Usuários

- Só atendentes cadastram usuários. Não há cadastro público.
- O cadastro define se a pessoa é atendente (`is_staff`).
- Um atendente **não pode alterar o próprio `is_staff` nem o próprio `is_active`**, para não perder o acesso à área do atendente. Ao editar a si mesmo, esses dois campos ficam com `disabled=True` no form (o Django ignora o valor enviado).
- Um atendente pode redefinir a senha de qualquer usuário. Se redefinir a própria, a view chama `update_session_auth_hash` para não derrubar a sessão.

### 3.6 Categorias

- Atendentes criam, renomeiam e excluem categorias. O nome é único.
- Categoria com chamados não pode ser excluída: `Ticket.category` usa `PROTECT`, e a view trata a `ProtectedError` com uma mensagem de erro.

---

## 4. Forms

| Form                             | Base               | Campos                                         | Observações                                                    |
| -------------------------------- | ------------------ | ---------------------------------------------- | -------------------------------------------------------------- |
| `accounts.forms.UserCreateForm`  | `UserCreationForm` | `username`, `email`, `is_staff`, `password1`, `password2` | `email` obrigatório; `is_staff` com rótulo "Atendente" |
| `accounts.forms.UserUpdateForm`  | `ModelForm`        | `username`, `email`, `is_staff`, `is_active`   | `email` obrigatório; rótulos "Atendente" e "Conta ativa"       |
| `SetPasswordForm` (do Django)    | `Form`             | `new_password1`, `new_password2`               | usado sem alteração para o atendente redefinir a senha         |
| `tickets.forms.CategoryForm`     | `ModelForm`        | `name`                                         | unicidade validada pelo próprio ModelForm                      |
| `tickets.forms.TicketForm`       | `ModelForm`        | `title`, `category`, `priority`, `description` | `requester` e `status` nunca vêm do form                       |
| `tickets.forms.CommentForm`      | `ModelForm`        | `body`                                         | `widget=Textarea(rows=3)`                                      |
| `tickets.forms.TicketFilterForm` | `Form` (GET)       | `q`, `status`, `priority`                      | todos opcionais; `status` e `priority` com opção vazia "Todos" |

---

## 5. Rotas

### 5.1 Mapa

`core/urls.py` declara a landing page da raiz (`home`), `contas/login/` e `contas/logout/` (views prontas do Django, sem incluir `django.contrib.auth.urls`, que traria rotas de senha sem template), inclui `accounts.urls` em `chamados/usuarios/` e `tickets.urls` na raiz. Não há rota `admin/`.

| Método    | URL                            | Nome                    | View                            | Acesso                       |
| --------- | ------------------------------ | ----------------------- | ------------------------------- | ---------------------------- |
| GET       | `/`                            | `home`                  | `TemplateView` (`home.html`)    | público                      |
| GET, POST | `/contas/login/`               | `login`                 | `auth_views.LoginView`          | público                      |
| POST      | `/contas/logout/`              | `logout`                | `auth_views.LogoutView`         | logado                       |
| GET       | `/chamados/`                   | `tickets:list`          | `TicketListView` (CBV)          | logado                       |
| GET, POST | `/chamados/novo/`              | `tickets:create`        | `TicketCreateView` (CBV)        | logado                       |
| GET       | `/chamados/<int:pk>/`          | `tickets:detail`        | `TicketDetailView` (CBV)        | logado + visível             |
| GET, POST | `/chamados/<int:pk>/editar/`   | `tickets:update`        | `TicketUpdateView` (CBV)        | logado + `can_edit`          |
| POST      | `/chamados/<int:pk>/comentar/` | `tickets:comment`       | `add_comment` (FBV)             | logado + `can_comment`       |
| POST      | `/chamados/<int:pk>/assumir/`  | `tickets:assign`        | `assign_ticket` (FBV)           | logado + `can_assign`        |
| POST      | `/chamados/<int:pk>/status/`   | `tickets:change_status` | `change_status` (FBV)           | logado + transição permitida |
| GET       | `/chamados/usuarios/`          | `accounts:user_list`    | `UserListView` (CBV)            | atendente                    |
| GET, POST | `/chamados/usuarios/novo/`     | `accounts:user_create`  | `UserCreateView` (CBV)          | atendente                    |
| GET, POST | `/chamados/usuarios/<int:pk>/editar/` | `accounts:user_update` | `UserUpdateView` (CBV)   | atendente                    |
| GET, POST | `/chamados/usuarios/<int:pk>/senha/`  | `accounts:user_password` | `UserPasswordView` (CBV) | atendente                   |
| GET       | `/chamados/categorias/`        | `tickets:category_list`   | `CategoryListView` (CBV)      | atendente                    |
| GET, POST | `/chamados/categorias/nova/`   | `tickets:category_create` | `CategoryCreateView` (CBV)    | atendente                    |
| GET, POST | `/chamados/categorias/<int:pk>/editar/`  | `tickets:category_update` | `CategoryUpdateView` (CBV) | atendente             |
| POST      | `/chamados/categorias/<int:pk>/excluir/` | `tickets:category_delete` | `delete_category` (FBV)    | atendente             |

Em `tickets/urls.py`, as rotas de categoria vêm antes de `chamados/<int:pk>/`. Não há conflito (o conversor `int` não casa com `categorias`), mas a ordem deixa a leitura mais clara.
### 5.2 Convenções de resposta

| Situação                                                           | Resposta                                                                    |
| ------------------------------------------------------------------ | --------------------------------------------------------------------------- |
| Usuário não logado em rota protegida                               | Redirect para `login?next=<url>` (`LoginRequiredMixin` / `@login_required`) |
| Chamado não visível para o usuário                                 | **404**                                                                     |
| Página GET de uma ação não permitida (ex.: editar chamado fechado) | **403**                                                                     |
| Usuário logado sem `is_staff` em rota do atendente (GET ou POST)   | **403**                                                                     |
| POST de ação não permitida em um chamado                           | `messages.error` + redirect para `tickets:detail`                           |
| POST válido                                                        | `messages.success` + redirect (padrão Post/Redirect/Get)                    |
| Form inválido em página com form                                   | Mesma página re-renderizada com erros, status 200                           |
| Método HTTP errado em rota só-POST                                 | **405** (`@require_POST`)                                                   |

### 5.3 Detalhe de cada rota

#### `login` / `logout`

Views prontas do Django (`auth_views.LoginView` e `auth_views.LogoutView`). Template: `accounts/login.html`, escrito por nós, passado com `LoginView.as_view(template_name="accounts/login.html")` (não há pasta `templates/registration/`). Não há página de registro: o app `accounts` só tem a tela de login, que usa a `LoginView` do Django, e a gestão de usuários feita por atendentes. Logout só aceita POST (padrão do Django 5). Conta inativa não entra.

#### `tickets:list`

- **Query string:** `?q=&status=&priority=&page=`, validada por `TicketFilterForm`.
- **Queryset:** `Ticket.objects.visible_to(user).select_related("category", "requester", "assignee")`, depois:
  - `q` → `Q(title__icontains=q) | Q(description__icontains=q)`
  - `status` → `status=status`
  - `priority` → `priority=priority`
- **Paginação:** `paginate_by = 10`.
- **Contexto:** `tickets` (página atual), `page_obj`, `filter_form`, `querystring` (filtros sem `page`, para os links de paginação).

#### `tickets:create`

- **GET:** `tickets/ticket_form.html` com `TicketForm` vazio.
- **POST válido:** em `form_valid`, `form.instance.requester = request.user`; salva com `status=OPEN`; mensagem "Chamado #N aberto."; redirect para `tickets:detail`.

#### `tickets:detail`

- **Queryset:** `visible_to(user)`.
- **Contexto:** `ticket`, `comments` (`ticket.comments.select_related("author")`), `comment_form` (`CommentForm()`), `can_edit`, `can_comment`, `can_assign`, `transitions` (lista de `(valor, rótulo)` a partir de `allowed_transitions(user)`).

#### `tickets:update`

- **Queryset:** `visible_to(user)`; se `not ticket.can_edit(user)` → 403.
- **GET:** `tickets/ticket_form.html` com o form preenchido.
- **POST válido:** salva, mensagem "Chamado atualizado.", redirect para `tickets:detail`.

#### `tickets:comment`

- **Entrada:** `body`.
- Busca o chamado em `visible_to(user)` (404 se não achar). Se `not can_comment` → erro + redirect.
- **Válido:** cria `Comment(ticket=ticket, author=user)`, mensagem "Comentário adicionado.", redirect para `tickets:detail`.
- **Inválido (body vazio):** `messages.error("O comentário não pode ficar vazio.")` + redirect.

#### `tickets:assign`

- **Entrada:** nenhuma.
- Chama `ticket.assign_to(user)`. Sucesso: "Você assumiu o chamado #N.". `PermissionDenied`: "Este chamado não pode ser assumido.". Redirect para `tickets:detail` nos dois casos.

#### `tickets:change_status`

- **Entrada:** `status` (valor de `Ticket.Status`).
- Chama `ticket.change_status(user, status)`. Sucesso: "Status alterado para <rótulo>.". `PermissionDenied`: "Mudança de status não permitida.". Redirect para `tickets:detail`.

#### `accounts:user_list`

- **Queryset:** `User.objects.order_by("username")`. Sem paginação.
- **Contexto:** `users`.

#### `accounts:user_create`

- **GET:** `accounts/user_form.html` com `UserCreateForm` vazio.
- **POST válido:** cria o usuário (com `is_staff` conforme o form), mensagem "Usuário <username> cadastrado.", redirect para `accounts:user_list`. O atendente continua logado com a própria conta (não faz `login()` do usuário novo).

#### `accounts:user_update`

- **GET:** `accounts/user_form.html` com `UserUpdateForm` preenchido.
- Se o usuário editado é o próprio `request.user`, `get_form` marca `is_staff` e `is_active` com `disabled=True`.
- **POST válido:** salva, mensagem "Usuário atualizado.", redirect para `accounts:user_list`.

#### `accounts:user_password`

- **GET:** `accounts/user_password.html` com `SetPasswordForm(user=<usuário>)`.
- **POST válido:** salva a nova senha; se o usuário é o próprio `request.user`, chama `update_session_auth_hash`. Mensagem "Senha de <username> redefinida.", redirect para `accounts:user_list`.

#### `tickets:category_list`

- **Queryset:** `Category.objects.annotate(ticket_count=Count("tickets"))`.
- **Contexto:** `categories`.

#### `tickets:category_create` / `tickets:category_update`

- **GET:** `tickets/category_form.html` com `CategoryForm` (vazio ou preenchido).
- **POST válido:** salva, mensagem "Categoria criada." ou "Categoria atualizada.", redirect para `tickets:category_list`.
- **Nome repetido:** erro do próprio ModelForm abaixo do campo.

#### `tickets:category_delete`

- **Entrada:** nenhuma.
- Busca a categoria (404 se não existir) e tenta `delete()`.
- **Sucesso:** "Categoria <nome> excluída.".
- **`ProtectedError`:** "A categoria <nome> tem chamados e não pode ser excluída.".
- Redirect para `tickets:category_list` nos dois casos.

---

## 6. Primeiro acesso

Sem Admin e sem cadastro público, o primeiro atendente nasce pelo terminal:

```bash
python manage.py createsuperuser
```

O usuário criado já tem `is_staff=True`, então entra como atendente e cadastra os demais em `/chamados/usuarios/novo/`.
