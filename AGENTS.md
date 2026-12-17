# AGENTS.md

Instruções para agentes de código (e pessoas) que forem trabalhar no Ticketo. Leia antes de alterar qualquer arquivo.

## O projeto

Ticketo é um help desk simples em Django, feito para **estudo**. O objetivo é praticar o básico do Django em um app pequeno e completo. Quando houver dúvida entre "mais completo" e "mais simples", escolha o mais simples.

## Fontes da verdade

As specs definem o comportamento. Não invente regra, campo, rota ou texto que não esteja nelas.

| Arquivo                                      | Use para                                                              |
| -------------------------------------------- | --------------------------------------------------------------------- |
| [specs/overview.md](specs/overview.md)       | Escopo, perfis, ciclo de vida, estrutura de pastas                    |
| [specs/contracts.md](specs/contracts.md)     | Settings, banco, models, regras de negócio, forms, rotas              |
| [specs/interfaces.md](specs/interfaces.md)   | Templates, conteúdo de cada página, layout, cores, uso da marca       |
| [specs/tasks.md](specs/tasks.md)             | Ordem de implementação, o que já foi feito e o roteiro de verificação |
| [static/css/style.css](static/css/style.css) | Vocabulário de classes CSS (no cabeçalho do arquivo)                  |

Se o código e a spec divergirem, a spec vence. Se a spec estiver ambígua ou incompleta, pergunte em vez de decidir sozinho.

## Fluxo de trabalho

1. Pegue a próxima tarefa não marcada em [specs/tasks.md](specs/tasks.md), respeitando a ordem das fases.
2. Implemente só o que a tarefa pede.
3. Rode `python manage.py check` e confira o resultado no navegador (o projeto **não tem testes automatizados**).
4. Marque a tarefa como `[x]` em `specs/tasks.md`.
5. Ao mudar um model, gere a migration (`python manage.py makemigrations`) e inclua-a no mesmo commit.

## Stack e restrições

- Python 3.12 ou 3.13, Django 5.x, PostgreSQL 17 (Docker Compose em desenvolvimento).
- **Dependências: só `Django` e `psycopg[binary]`.** Não adicione pacotes (DRF, crispy-forms, django-filter, django-environ, python-dotenv, htmx, Tailwind etc.).
- Configuração do banco, `SECRET_KEY` e `DEBUG` vêm de variáveis de ambiente lidas com `os.environ.get`, com padrões de desenvolvimento iguais aos do `.env.example`.
- **Sem Django Admin:** `django.contrib.admin` fica fora de `INSTALLED_APPS` e não há rota `admin/`. Não crie `admin.py`.
- **Sem cadastro público:** usuários são criados por atendentes em `/chamados/usuarios/`. O primeiro atendente sai do `createsuperuser`.
- **Sem testes automatizados:** não crie `tests.py` nem pastas `tests/`. A conferência é o roteiro manual da Fase 9 de `specs/tasks.md`.
- Model `User` padrão do Django. Não crie model de usuário customizado, grupos nem permissões customizadas: `is_staff` separa solicitante de atendente.
- Sem JavaScript obrigatório. Toda ação é um link (GET) ou um `<form method="post">` com `{% csrf_token %}`.
- Fora do escopo: e-mail, anexos, API REST, SLA, relatórios, deploy.

## Convenções de código

- **Idioma:** código (models, campos, views, nomes de rota, variáveis) em inglês. Textos exibidos ao usuário e caminhos de URL em português (`/chamados/novo/`).
- **Mensagens:** use exatamente os textos da spec ("Chamado #N aberto.", "Usuário <username> cadastrado." etc.).
- **Rotas:** sempre por nome com namespace (`tickets:detail`, `accounts:user_create`). Nunca escreva URL fixa em template ou view; use `{% url %}`, `reverse` ou `get_absolute_url`.
- **Views:** CBVs para listar, ver, criar e editar; FBVs com `@login_required` + `@require_POST` para ações (comentar, assumir, mudar status, excluir categoria).
- **Post/Redirect/Get:** todo POST bem-sucedido termina em `messages.success` + redirect.

## Regras de negócio

As regras de chamado ficam no model `Ticket` e no `TicketQuerySet`, **nunca** nas views nem nos templates:

- `Ticket.objects.visible_to(user)`: atendente vê tudo; solicitante vê só os seus.
- `can_edit`, `can_comment`, `can_assign`, `allowed_transitions`.
- `assign_to(user)` e `change_status(user, new_status)` validam, aplicam e salvam; se a validação falhar, levantam `PermissionDenied`.

Pontos que não podem quebrar:

- **Invariante:** `status == OPEN` se e somente se `assignee is None`.
- "Assumir" (`open → in_progress`) acontece só por `assign_to`, nunca por `change_status`. Por isso `allowed_transitions` não inclui `in_progress`.
- Reabrir (`resolved → open`) limpa o `assignee`. `closed` é estado final.
- Toda busca de chamado por `pk` parte de `visible_to(request.user)`. Chamado fora dele responde **404**, para não revelar que existe.

Área do atendente (usuários e categorias):

- CBVs usam `StaffRequiredMixin` (`accounts/mixins.py`). FBVs checam `request.user.is_staff` e levantam `PermissionDenied`; não use `@user_passes_test`, que redireciona em vez de responder 403.
- **Usuários nunca são excluídos**, só desativados (`is_active=False`): `Ticket.requester` usa `CASCADE`.
- Um atendente não pode alterar o próprio `is_staff` nem o próprio `is_active` (campos com `disabled=True` no form).
- Categoria com chamados não pode ser excluída (`PROTECT`); trate a `ProtectedError` com mensagem de erro.

Convenções de resposta ([contracts.md §5.2](specs/contracts.md#52-convenções-de-resposta)):

| Situação                                 | Resposta                               |
| ---------------------------------------- | -------------------------------------- |
| Anônimo em rota protegida                | redirect para `login?next=`            |
| Chamado não visível                      | 404                                    |
| GET de ação não permitida                | 403                                    |
| Solicitante em rota do atendente         | 403                                    |
| POST de ação não permitida em um chamado | `messages.error` + redirect ao detalhe |
| Método errado em rota só-POST            | 405                                    |

## Templates e CSS

- A raiz `/` é a **landing page pública** (`home`, `TemplateView` com `home.html`), sem redirect, para anônimo e logado. O logo (`.brand`) leva a ela em todos os layouts. Spec em [interfaces.md §4.0](specs/interfaces.md#40-landing-page).
- `base.html` tem só o `<head>` (SEO, ícones, CSS) e `{% block body %}`, sem header nem `<main>`. Não há pasta de layouts: cada app tem seu `base.html` na própria pasta de templates. Spec em [interfaces.md §3](specs/interfaces.md#3-layouts).
  - `home.html`, `403.html` e `404.html` estendem `base.html` direto, com layout próprio.
  - `accounts/base.html` é o layout do login (cartão à esquerda, ilustração à direita); `accounts/login.html` o estende.
  - `tickets/base.html` é o layout da área logada (sidebar em cor de contraste). As páginas de `tickets/` e as telas de usuários (`accounts/user_*.html`) o estendem e preenchem `{% block content %}`.
  - Todos preenchem `{% block title %}`.
- Etiquetas de status e prioridade vêm dos partials `_status_badge.html` e `_priority_badge.html`.
- Os templates não repetem regras: botões de status saem de `transitions` e as permissões vêm de `can_*`, tudo calculado na view.
- O CSS em `static/css/style.css` já está pronto. Use as classes do vocabulário no cabeçalho do arquivo e evite criar classes novas ou CSS inline. Se precisar de uma classe nova, adicione-a no `style.css`, na seção correspondente.
- Logo, ícones e metadados: siga [interfaces.md §6](specs/interfaces.md#6-marca-logo-ícones-e-metadados). Use os SVGs prontos de `static/assets/`; não recrie o logo com texto ou CSS.

## Comandos

```bash
docker compose up -d                       # sobe o PostgreSQL
python manage.py runserver                 # servidor de desenvolvimento
python manage.py check                     # checagem de configuração
python manage.py makemigrations            # após mudar models
python manage.py migrate
python manage.py loaddata categories       # categorias iniciais
python manage.py createsuperuser           # primeiro atendente
python manage.py shell                     # conferir regras do model
```

## Não faça

- Não adicione dependências além de `Django` e `psycopg[binary]`.
- Não use nem reative o Django Admin.
- Não crie testes automatizados.
- Não coloque regra de negócio em view ou template.
- Não exclua usuários; desative.
- Não altere as specs para justificar o código. Se a spec precisar mudar, proponha a mudança.
- Não edite migrations já aplicadas; crie uma nova.
- Não faça commit de `.env`, `.venv/`, `__pycache__/` nem da pasta `brand/` (ela fica fora do git).
- Não altere os arquivos de marca em `static/assets/`.
