# Ticketo — Tarefas de desenvolvimento

Checklist para construir o Ticketo do zero até a [definição de pronto](overview.md#definição-de-pronto). Segue o [roteiro de construção](overview.md#roteiro-de-construção). Cada fase termina com algo funcionando no navegador.

Fontes da verdade:

- [overview.md](overview.md): escopo, perfis, ciclo de vida, estrutura
- [contracts.md](contracts.md): settings, banco, models, regras, forms, rotas
- [interfaces.md](interfaces.md): templates, páginas, layout, cores, marca
- [../static/css/style.css](../static/css/style.css): CSS pronto, com o vocabulário de classes no cabeçalho do arquivo

Se houver dúvida entre "mais completo" e "mais simples", escolha o mais simples.

---

## Estado atual

- [x] Especificações escritas (`specs/`)
- [x] Assets de marca prontos (`static/assets/logo`, `static/assets/icons`, `static/assets/og`)
- [x] CSS completo (`static/css/style.css`), menos a seção da sidebar (Fase 1.3) e a da landing (Fase 8.1)
- [x] `README.md` e `AGENTS.md` escritos
- [x] Projeto Django `core/` criado, com os apps `accounts` e `tickets` (Fases 0, 1.1 e 1.2 prontas)
- [x] Repositório git iniciado
- [x] `base.html` com o `<head>` (SEO, ícones, CSS) e `{% block body %}`; falta o layout da área logada, `tickets/base.html` (Fase 1.3)

---

## Decisões de arquitetura (ler antes de começar)

1. **Sem Django Admin.** `django.contrib.admin` fica fora de `INSTALLED_APPS`, não há rota `admin/` e os `admin.py` do `startapp` são apagados. Usuários e categorias são geridos por telas próprias, só para atendentes.
2. **Sem cadastro público.** Atendentes cadastram os usuários em `/chamados/usuarios/`. O primeiro atendente sai de `python manage.py createsuperuser`.
3. **Usuários não são excluídos, são desativados.** `Ticket.requester` usa `CASCADE`, então excluir um usuário apagaria os chamados dele. O atendente não pode tirar o próprio `is_staff` nem desativar a si mesmo.
4. **Sem testes automatizados.** A conferência é manual, pelo roteiro da Fase 9. Por isso, ao terminar cada fase, rode `python manage.py check` e teste no navegador com dois usuários.
5. **PostgreSQL no Docker Compose.** O `settings.py` lê a conexão de variáveis de ambiente, com padrões iguais aos do `.env.example`. Dependências Python: só `Django` e `psycopg[binary]`.
6. **Regras no model, não na view.** `can_edit`, `can_comment`, `can_assign`, `allowed_transitions`, `assign_to` e `change_status` ficam em `Ticket`. As views só chamam esses métodos e convertem `PermissionDenied` em mensagem ou 403.
7. **"Assumir" não entra em `allowed_transitions`.** A passagem `open → in_progress` acontece só por `assign_to`; senão o detalhe mostraria um botão de status duplicado. `change_status` cobre só `in_progress → resolved`, `resolved → closed` e `resolved → open`.
8. **Invariante `status == OPEN ⇔ assignee is None`.** `assign_to` define o `assignee`; reabrir limpa o `assignee`.
9. **Visibilidade = 404; tela do atendente = 403.** Toda busca de chamado por `pk` parte de `Ticket.objects.visible_to(request.user)`. Solicitante logado em tela de usuários ou categorias recebe 403 (`StaffRequiredMixin`).
10. **Estado vazio da lista.** Para mostrar "Abrir meu primeiro chamado" só a quem nunca abriu chamado, a view passa `has_any_tickets` no contexto.
11. **Versão do Python.** A máquina tem Python 3.15; o Django 5.x pode não suportá-lo. Crie o venv com Python 3.12 ou 3.13.
12. **Convenção de nomes:** código em inglês; textos para o usuário e caminhos de URL em português.
13. **Um `<head>`, um layout por área.** `base.html` tem só o `<head>` (SEO, ícones, CSS) e `{% block body %}`. Não há pasta de layouts: cada app tem seu `base.html`. `tickets/base.html` é a área logada (sidebar em cor de contraste) e vale também para as telas de usuários; `accounts/base.html` é o login (cartão à esquerda, ilustração à direita). `home.html`, `403.html` e `404.html` estendem `base.html` direto. Ver [interfaces.md §3](interfaces.md#3-layouts).
14. **Links da sidebar entram junto com as rotas.** Cada link da sidebar é adicionado na fase em que a rota dele passa a existir; senão o `{% url %}` quebra com `NoReverseMatch`.

---

## Fase 0 — Ambiente

### 0.1 Repositório

- [x] `git init`
- [x] Criar `.gitignore`:
- [x] `brand/` (a pasta de marca não vai para o git)
- [x] `.env`
- [x] `.venv/`, `__pycache__/`, `*.pyc`
- [x] `staticfiles/`
- [x] Primeiro commit com `specs/`, `static/`, `README.md`, `AGENTS.md` e `.gitignore`
- [x] Conferir com `git status` que `brand/` não aparece

### 0.2 Python

- [x] Criar o venv com Python 3.12 ou 3.13: `py -3.13 -m venv .venv` (Windows) e ativá-lo
- [x] `pip install "Django>=5.2,<6" "psycopg[binary]>=3.2"`
- [x] `pip freeze > requirements.txt`
- [x] Verificar: `python -m django --version`

### 0.3 PostgreSQL ([contracts.md §1.1](contracts.md#11-banco-de-dados-postgresql))

- [x] Criar `.env.example` com `POSTGRES_DB=ticketo`, `POSTGRES_USER=ticketo`, `POSTGRES_PASSWORD=ticketo`, `POSTGRES_HOST=localhost`, `POSTGRES_PORT=5432`
- [x] Copiar para `.env`
- [x] Criar `compose.yml`:
- [x] Serviço `db` com a imagem `postgres:17`
- [x] `environment` com `POSTGRES_DB`, `POSTGRES_USER` e `POSTGRES_PASSWORD` vindos do `.env`
- [x] Porta `${POSTGRES_PORT:-5432}:5432`
- [x] Volume nomeado `pgdata` em `/var/lib/postgresql/data`
- [x] `healthcheck` com `pg_isready`
- [x] `docker compose up -d` e conferir com `docker compose ps` (status `healthy`)

**Pronto quando:** o venv está ativo, o Django importa e o Postgres responde no Docker.

---

## Fase 1 — Setup do projeto

### 1.1 Projeto e apps

- [x] `django-admin startproject core .` (o `manage.py` fica na raiz)
- [x] `python manage.py startapp accounts` e `python manage.py startapp tickets`
- [x] Apagar `admin.py` e `tests.py` dos dois apps
- [ ] Criar `tickets/fixtures/` (o JSON vem na Fase 2)

### 1.2 `core/settings.py` ([contracts.md §1](contracts.md#1-configuração-coresettingspy))

- [x] Remover `django.contrib.admin` de `INSTALLED_APPS`; adicionar `accounts` e `tickets`
- [x] `DATABASES` com PostgreSQL lendo `POSTGRES_*` de `os.environ` (padrões iguais ao `.env.example`)
- [x] `SECRET_KEY` e `DEBUG` lidos de `DJANGO_SECRET_KEY` e `DJANGO_DEBUG`, com padrões de desenvolvimento
- [x] `LANGUAGE_CODE = "pt-br"` e `TIME_ZONE = "America/Sao_Paulo"` (manter `USE_TZ = True`)
- [x] `TEMPLATES["DIRS"] = [BASE_DIR / "templates"]`
- [x] `STATICFILES_DIRS = [BASE_DIR / "static"]`
- [x] `LOGIN_URL = "login"`, `LOGIN_REDIRECT_URL = "tickets:list"`, `LOGOUT_REDIRECT_URL = "login"`
- [x] Confirmar os context processors `request` e `messages` (padrão)
- [x] `core/urls.py`: remover a rota `admin/` e o import do admin
- [x] `python manage.py migrate` (cria as tabelas do `auth` e `sessions` no Postgres)

### 1.3 Layouts ([interfaces.md §3](interfaces.md#3-layouts))

- [ ] Criar `templates/` com `partials/`, `accounts/` e `tickets/` (sem `layouts/` nem `registration/`)
- [x] `templates/base.html` (só o `<head>`, sem header nem `<main>`; [interfaces.md §3.1](interfaces.md#31-basehtml-só-o-head)):
  - [x] `{% load static %}`, `<html lang="pt-br">`, `<meta charset>`, `<meta name="viewport">`
  - [x] `<title>{% block title %}{% endblock %} · Ticketo</title>`
  - [x] Ícones e metadados de [interfaces.md §6](interfaces.md#6-marca-logo-ícones-e-metadados) colados no `<head>`
  - [x] `<link rel="stylesheet" href="{% static 'css/style.css' %}">`
  - [x] `<body>{% block body %}{% endblock %}</body>`
- [x] `templates/tickets/base.html` (área logada; [interfaces.md §3.2](interfaces.md#32-área-logada-ticketsbasehtml)): estende `base.html` e preenche `{% block body %}`
  - [x] `.app-shell` com `<aside class="sidebar">` e `<main class="site-main">`
  - [x] Na sidebar: `.brand` com `ticketo-symbol-white.svg` (28×28, `alt=""`) + "Ticketo", link para `home`
  - [x] Na sidebar: `<nav class="site-nav">` vazio por enquanto (os links entram nas Fases 3, 4 e 7, junto com as rotas)
  - [x] `<main class="site-main"><div class="container">` com `{% include "partials/_messages.html" %}` + `{% block content %}`
- [x] `partials/_messages.html`: `.messages` com `.message.message--{{ message.tags }}`
- [x] `static/css/style.css`, numa seção própria "Sidebar":
  - [x] Token Carbono claro (`#A898FF`) em `:root`
  - [x] `.app-shell` (sidebar à esquerda, conteúdo à direita) e `.sidebar` (fundo Tinta `#1F1B2D`, texto branco)
  - [x] Regras `.sidebar .brand`, `.sidebar .site-nav`, `.sidebar .nav-link` (ativo com Carbono claro), `.sidebar .nav-user` e `.sidebar .nav-logout`, com os links empilhados
  - [x] No celular (~375px), a sidebar vira uma barra no topo, só com CSS
  - [x] Listar `.app-shell` e `.sidebar` no vocabulário do cabeçalho do arquivo
- [x] Rota temporária na raiz (`TemplateView`) para conferir o layout
- [ ] Rota temporária: `path("", TemplateView.as_view(template_name="tickets/base.html"), name="home")`. O nome `home` já existe para o logo funcionar; na Fase 8.1 o template vira `home.html`

**Pronto quando:** o `runserver` mostra a sidebar escura com o logo, o CSS e o favicon, conectado ao Postgres.

---

## Fase 2 — Models e fixtures

### 2.1 Models ([contracts.md §2](contracts.md#2-models-ticketsmodelspy))

- [ ] `Category`: `name` (`CharField(50)`, `unique=True`), `Meta.ordering = ["name"]`, `__str__`
- [ ] `Ticket`:
  - [ ] `Status` e `Priority` (`TextChoices`) com os valores e rótulos da spec
  - [ ] Campos `title`, `description`, `category` (PROTECT), `priority`, `status`, `requester` (CASCADE), `assignee` (SET_NULL), `created_at`, `updated_at`, com os `related_name` da spec
  - [ ] `Meta.ordering = ["-created_at"]`, `__str__`, `get_absolute_url()`
- [ ] `Comment`: `ticket`, `author`, `body`, `created_at`, `Meta.ordering = ["created_at"]`
- [ ] `ForeignKey` para usuário via `settings.AUTH_USER_MODEL`

### 2.2 Regras de negócio ([contracts.md §3](contracts.md#3-regras-de-negócio))

- [ ] `TicketQuerySet.visible_to(user)` e `objects = TicketQuerySet.as_manager()`
- [ ] `can_edit(user)`, `can_comment(user)`, `can_assign(user)`
- [ ] `allowed_transitions(user)`:
  - [ ] `in_progress` + `user == assignee` → `[RESOLVED]`
  - [ ] `resolved` + `user == requester` → `[CLOSED, OPEN]`
  - [ ] demais casos → `[]`
- [ ] `assign_to(user)`: valida, define `assignee` e `IN_PROGRESS`, salva; senão `PermissionDenied`
- [ ] `change_status(user, new_status)`: valida; reabrir limpa `assignee`; salva; senão `PermissionDenied`

### 2.3 Migrations e dados iniciais

- [ ] `python manage.py makemigrations` e `python manage.py migrate`
- [ ] `tickets/fixtures/categories.json` com Acesso, Hardware, Software, Rede e Outros
- [ ] `python manage.py loaddata categories`
- [ ] `python manage.py createsuperuser` (primeiro atendente)
- [ ] No `python manage.py shell`, criar um solicitante e um chamado e conferir `visible_to`, `assign_to` e `change_status`, inclusive os casos que levantam `PermissionDenied`

**Pronto quando:** as tabelas existem no Postgres, as categorias estão carregadas e as regras respondem certo no shell.

---

## Fase 3 — Autenticação e usuários

### 3.1 Login e logout

- [ ] `core/urls.py`: `contas/login/` (`LoginView.as_view(template_name="accounts/login.html")`, name `login`) e `contas/logout/` (`LogoutView`, name `logout`), sem incluir `django.contrib.auth.urls`
- [x] `accounts/base.html` ([interfaces.md §3.3](interfaces.md#33-login-accountsbasehtml)): estende `base.html` e preenche `{% block body %}` com `<main class="auth">` > `.auth-panel` > `.ticket.auth-card` (o `.brand` no topo, link para `home`, e `{% block content %}`) e `.auth-aside` com `assets/illustrations/login-aside.svg`; sem sidebar, header nem avisos
- [ ] `accounts/login.html` ([interfaces.md §4.1](interfaces.md#41-login)): estende `accounts/base.html`; erro geral (`.errorlist.nonfield`), `<input type="hidden" name="next">`, rodapé `.auth-card__footer` "Não tem conta? Peça a um atendente."
- [ ] `tickets/base.html`: pé da sidebar com `.nav-user`: nome (`.nav-user__name`), `.badge--staff` "Atendente" se `is_staff` e "Sair" (`<form method="post" action="{% url 'logout' %}">` + `{% csrf_token %}` + `<button class="nav-logout">`)

### 3.2 Área do atendente

- [ ] `accounts/mixins.py`: `StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin)` com `test_func` → `is_staff`

### 3.3 Gestão de usuários ([contracts.md §3.5](contracts.md#35-usuários))

- [ ] `accounts/forms.py`:
  - [ ] `UserCreateForm(UserCreationForm)`: `username`, `email` (obrigatório), `is_staff` (rótulo "Atendente")
  - [ ] `UserUpdateForm(ModelForm)`: `username`, `email`, `is_staff` ("Atendente"), `is_active` ("Conta ativa")
- [ ] `accounts/urls.py` (`app_name = "accounts"`), incluído em `chamados/usuarios/` no `core/urls.py`
- [ ] `UserListView`: `User.objects.order_by("username")`, contexto `users`
- [ ] `UserCreateView`: "Usuário <username> cadastrado.", redirect para a lista, sem fazer `login()` do usuário novo
- [ ] `UserUpdateView`: ao editar a si mesmo, `is_staff` e `is_active` com `disabled=True` em `get_form`; "Usuário atualizado."
- [ ] `UserPasswordView` com `SetPasswordForm(user=...)`: "Senha de <username> redefinida."; `update_session_auth_hash` se for a própria senha
- [ ] Templates ([interfaces.md §4.5](interfaces.md#45-usuários-só-atendente)), estendendo `tickets/base.html` (área logada, não `accounts/base.html`): `accounts/user_list.html`, `accounts/user_form.html`, `accounts/user_password.html`
- [ ] Sidebar (`tickets/base.html`): link "Usuários" (`accounts:user_list`), só se `is_staff`, com `aria-current="page"` quando ativo

**Pronto quando:** o atendente entra, cadastra um solicitante e outro atendente, desativa e reativa uma conta e redefine uma senha; o solicitante cadastrado consegue entrar; conta desativada não entra.

---

## Fase 4 — CRUD de chamados

### 4.1 Rotas e forms

- [ ] `tickets/urls.py` (`app_name = "tickets"`): `chamados/`, `chamados/novo/`, `chamados/<int:pk>/`, `chamados/<int:pk>/editar/`
- [ ] `TicketForm(ModelForm)`: `title`, `category`, `priority`, `description`

### 4.2 Views (CBVs com `LoginRequiredMixin`)

- [ ] `TicketListView` (simples): `visible_to(user).select_related(...)`, `context_object_name = "tickets"`
- [ ] `TicketCreateView`: `requester = request.user`, "Chamado #N aberto.", redirect para o detalhe
- [ ] `TicketDetailView`: `get_queryset` com `visible_to`; contexto `comments`, `comment_form`, `can_edit`, `can_comment`, `can_assign`, `transitions`
- [ ] `TicketUpdateView`: `visible_to`; `PermissionDenied` (403) se `not can_edit`; "Chamado atualizado."

### 4.3 Templates

Os templates de `tickets/` estendem `tickets/base.html` e preenchem `{% block title %}` e `{% block content %}`.

- [ ] Sidebar (`tickets/base.html`): links "Chamados" (`tickets:list`) e "Novo chamado" (`tickets:create`), com `aria-current="page"` no ativo
- [ ] `partials/_status_badge.html` e `partials/_priority_badge.html`
- [ ] `tickets/ticket_list.html` (simples): título "Meus chamados" / "Todos os chamados", tabela com etiquetas, `.ticket-id`, `|timesince`; colunas "Solicitante" e "Responsável" só para atendente
- [ ] `tickets/ticket_form.html`: "Novo chamado" / "Editar chamado #N", campos na ordem da spec, "Salvar" e "Cancelar"
- [ ] `tickets/ticket_detail.html`: `.back-link`, `article.ticket` com `.ticket__head`, `.ticket__tear` e `.ticket__body` (`|linebreaks`); "Editar" só se `can_edit`

**Pronto quando:** o solicitante abre, lista, vê e edita os próprios chamados; o chamado de outra pessoa dá 404; editar um chamado que não está aberto dá 403.

---

## Fase 5 — Interação (comentários, assumir, status)

- [ ] `CommentForm(ModelForm)`: `body` com `Textarea(rows=3)`
- [ ] Rotas `chamados/<int:pk>/comentar/`, `assumir/` e `status/`
- [ ] FBVs com `@login_required` + `@require_POST`, todas com redirect para o detalhe:
  - [ ] `add_comment`: 404 fora de `visible_to`; erro se `not can_comment`; "O comentário não pode ficar vazio."; "Comentário adicionado."
  - [ ] `assign_ticket`: "Você assumiu o chamado #N." / "Este chamado não pode ser assumido."
  - [ ] `change_status`: "Status alterado para <rótulo>." / "Mudança de status não permitida."
- [ ] Detalhe completo ([interfaces.md §4.4](interfaces.md#44-detalhe-do-chamado)):
  - [ ] `.actions`: "Assumir chamado" se `can_assign`; um form por item de `transitions` ("Marcar como resolvido", "Confirmar e fechar", "Reabrir"); fechado → `.notice` "Chamado fechado."
  - [ ] `.comments`: "Comentários (N)", `.comment` (+ `.comment--staff`), meta com autor, etiqueta e `|timesince`, corpo com `|linebreaks`; "Nenhum comentário ainda."
  - [ ] `.comment-form` só se `can_comment`; fechado → "Chamado fechado. Não é possível comentar."

**Pronto quando:** o ciclo completo funciona com dois usuários: abrir, assumir, comentar, resolver, fechar e reabrir.

---

## Fase 6 — Listagem completa (filtros, busca, paginação)

- [ ] `TicketFilterForm(Form)`: `q`, `status` e `priority` com opção vazia "Todos", todos opcionais
- [ ] `get_queryset` aplica `q` (`Q` em título e descrição), `status` e `priority`
- [ ] `paginate_by = 10`
- [ ] Contexto: `filter_form`, `querystring` (GET sem `page`), `has_any_tickets`
- [ ] Template: `<form method="get" class="filters">` com "Filtrar" e "Limpar"; `.pagination` mantendo os filtros e escondida com uma página só; `.empty-state` com "Abrir meu primeiro chamado" para solicitante sem chamados

**Pronto quando:** busca, filtros e paginação funcionam juntos e a troca de página mantém os filtros.

---

## Fase 7 — Categorias ([contracts.md §3.6](contracts.md#36-categorias))

- [ ] `CategoryForm(ModelForm)`: `name`
- [ ] Rotas `chamados/categorias/`, `nova/`, `<int:pk>/editar/` e `<int:pk>/excluir/`, antes de `chamados/<int:pk>/`
- [ ] `CategoryListView` (`StaffRequiredMixin`): `annotate(ticket_count=Count("tickets"))`
- [ ] `CategoryCreateView` / `CategoryUpdateView` (`StaffRequiredMixin`): "Categoria criada." / "Categoria atualizada."
- [ ] `delete_category` (FBV, `@login_required` + `@require_POST`): `PermissionDenied` se `not is_staff`; trata `ProtectedError`; "Categoria <nome> excluída." / "A categoria <nome> tem chamados e não pode ser excluída."
- [ ] Templates ([interfaces.md §4.6](interfaces.md#46-categorias-só-atendente)), estendendo `tickets/base.html`: `tickets/category_list.html` ("Excluir" só com `ticket_count == 0`, senão "em uso") e `tickets/category_form.html`
- [ ] Sidebar (`tickets/base.html`): link "Categorias" (`tickets:category_list`), só se `is_staff`, com `aria-current="page"` quando ativo

**Pronto quando:** o atendente cria, renomeia e exclui uma categoria vazia; a categoria em uso não é excluída; o solicitante recebe 403.

---

## Fase 8 — Landing page, páginas de erro e acabamento

### 8.1 Landing page ([interfaces.md §4.0](interfaces.md#40-landing-page))

- [ ] `core/urls.py`: trocar o template da rota `home` (temporária desde a Fase 1.3) para `home.html`: `path("", TemplateView.as_view(template_name="home.html"), name="home")` (pública, sem redirect)
- [ ] `templates/home.html` estendendo `base.html` direto: `{% block title %}` "Chamados de suporte" e o layout próprio em `{% block body %}` (sem a sidebar)
  - [ ] Header próprio `.site-header > .container`: `.brand` (link para `home`) e, para anônimo, link "Entrar" (`{% url 'login' %}`); logado vê só o logo
  - [ ] Conteúdo em `<main class="site-main"><div class="container">`
  - [ ] `.hero` com `.eyebrow`, `h1`, texto de apoio e botão `.btn--primary`: anônimo → "Entrar" (`{% url 'login' %}`); logado → "Ir para meus chamados" (`{% url 'tickets:list' %}`)
  - [ ] "Como funciona": `.steps` com três `.step` ("Abra", "Acompanhe", "Resolva")
  - [ ] Para anônimo, texto `.muted` "Não tem conta? Peça a um atendente."
- [ ] `static/css/style.css`: adicionar `.hero`, `.steps` e `.step` (e o que mais precisar) numa seção própria, e listar as classes novas no vocabulário do cabeçalho
- [ ] Conferir que o logo leva a `home` em todos os layouts (landing, login, sidebar e páginas de erro)
- [ ] Conferir no navegador, anônimo e logado, e no celular (~375px)

### 8.2 Páginas de erro ([interfaces.md §4.7](interfaces.md#47-páginas-de-erro))

- [ ] Os dois estendem `base.html` direto, sem a sidebar (podem aparecer para anônimo): header simples `.site-header > .container` só com o `.brand` (link para `home`) e `<main class="site-main"><div class="container">`
- [ ] `templates/403.html`: `.error-page`, `.error-page__code` "403", "Você não tem permissão para fazer isso." + link para a lista
- [ ] `templates/404.html`: "404", "Página não encontrada." + link para a lista
- [ ] Conferir com `DJANGO_DEBUG=0`, `ALLOWED_HOSTS = ["127.0.0.1", "localhost"]` e `runserver --insecure`

### 8.3 Revisão visual ([interfaces.md §5](interfaces.md#5-visual))

- [ ] Todas as páginas usam só as classes de `style.css`
- [ ] Cores das etiquetas conferem com a spec
- [ ] Celular (DevTools, ~375px): tabelas rolam na horizontal, a sidebar vira barra no topo, o header da landing quebra bem
- [ ] Navegação só por teclado com foco visível, inclusive na sidebar escura
- [ ] Favicon, apple-touch-icon e manifest sem 404 (aba Network) na landing, no login, na área logada e nas páginas de erro
- [ ] Landing, login e páginas de erro sem a sidebar; o `<head>` (título, ícones, Open Graph) igual em todos os layouts
- [ ] Opcional: definir uma regra para `.page-title` (está no vocabulário do CSS, mas sem estilo)

**Pronto quando:** `/` mostra a landing page para anônimo e logado, as páginas de erro aparecem com o visual do app e não há asset quebrado.

---

## Fase 9 — Verificação manual e entrega

Sem testes automatizados, este roteiro é a conferência final. Use dois navegadores (ou uma janela anônima) e um banco limpo: `docker compose down -v`, `docker compose up -d`, `migrate`, `loaddata categories`, `createsuperuser`.

### 9.1 Usuários

- [ ] Anônimo em `/` vê a landing page com o botão "Entrar", que leva ao login; logado vê "Ir para meus chamados"
- [ ] A landing e o login não mostram a sidebar; o logo do cartão de login volta para `/`
- [ ] Na sidebar, o solicitante vê "Chamados" e "Novo chamado"; o atendente vê também "Usuários" e "Categorias"
- [ ] Anônimo em `/chamados/` e em `/chamados/usuarios/` é mandado para o login com `?next=`
- [ ] Atendente cadastra o solicitante "joao" e o atendente "ana"
- [ ] Atendente não consegue tirar o próprio perfil de atendente nem se desativar
- [ ] Conta desativada não entra; reativada volta a entrar
- [ ] Senha redefinida pelo atendente funciona no login
- [ ] Solicitante em `/chamados/usuarios/` e em `/chamados/categorias/` recebe 403

### 9.2 Chamados

- [ ] joao abre um chamado: nasce "Aberto", sem responsável, com joao como solicitante
- [ ] joao edita o chamado enquanto está aberto
- [ ] ana assume: vira "Em andamento" com ana como responsável; joao não vê o botão "Assumir"
- [ ] Editar o chamado depois de assumido responde 403
- [ ] Os dois comentam; o comentário de ana aparece marcado como atendente
- [ ] Outro atendente não vê "Marcar como resolvido"; ana vê e resolve
- [ ] joao reabre: volta a "Aberto" sem responsável
- [ ] ana assume e resolve de novo; joao confirma e fecha
- [ ] Chamado fechado: sem botões de ação e sem form de comentário
- [ ] Um segundo solicitante trocando o `pk` na URL recebe 404
- [ ] Acessar `/chamados/<pk>/assumir/` por GET responde 405

### 9.3 Listagem e categorias

- [ ] Busca, filtros de status e prioridade e paginação (crie 11+ chamados) funcionam juntos
- [ ] Solicitante sem chamados vê "Abrir meu primeiro chamado"
- [ ] Categoria em uso não é excluída; categoria vazia é excluída
- [ ] Nome de categoria repetido mostra erro no form

### 9.4 Entrega

- [ ] `python manage.py check` sem avisos
- [ ] `README.md` revisado com o que foi construído (comandos, prints de tela se quiser)
- [ ] `git status` limpo, sem `brand/`, `.env` ou `.venv/` no repositório
- [ ] Commit final

---

## Fora do escopo

Não implementar agora (ver [overview.md](overview.md#escopo)): Django Admin, cadastro público, testes automatizados, recuperação de senha por e-mail, notificações, anexos, API REST, SLA e relatórios, frontend com framework JavaScript, deploy, model de usuário customizado, grupos ou permissões customizadas.
