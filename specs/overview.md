# Ticketo — Visão geral

## O que é

Ticketo é um sistema web de chamados (help desk) simples. Um usuário abre um chamado descrevendo um problema, um atendente assume esse chamado, conversa por comentários e o marca como resolvido. O solicitante confirma e fecha, ou reabre se o problema voltou.

Não há cadastro público: os atendentes cadastram os usuários e as categorias dentro da área logada. O Django Admin não é usado.

## Por que existe

É um projeto de estudo. O objetivo é praticar os conceitos básicos do Django em um app pequeno, completo e rápido de construir. Quando houver dúvida entre "mais completo" e "mais simples", a regra é escolher o mais simples.

## Conceitos de Django praticados

| Conceito                       | Onde aparece no Ticketo                                                     |
| ------------------------------ | --------------------------------------------------------------------------- |
| Projeto e apps                 | Projeto `core` com os apps `accounts` e `tickets`                           |
| Models e migrations            | `Category`, `Ticket`, `Comment`                                             |
| `TextChoices`                  | Status e prioridade do chamado                                              |
| Relacionamentos (`ForeignKey`) | Chamado → categoria, solicitante, atendente; comentário → chamado           |
| Banco de dados                 | PostgreSQL via Docker Compose, conexão por variáveis de ambiente            |
| URLs com `name` e `namespace`  | `tickets:detail`, `accounts:user_create`                                    |
| Views baseadas em função       | Ações POST (comentar, assumir, mudar status, excluir categoria)             |
| Views baseadas em classe       | Listagem, detalhe, criação e edição de chamados, usuários e categorias      |
| Forms e ModelForms             | Chamado, comentário, usuário, categoria, filtros                            |
| Templates e herança            | `base.html` + `{% block %}` + `{% include %}`                               |
| Arquivos estáticos             | `static/css` e `static/assets`                                              |
| Autenticação                   | Login e logout com `django.contrib.auth`                                    |
| Gestão de usuários             | `UserCreationForm` estendido, usado por atendentes                          |
| Autorização                    | `LoginRequiredMixin`, `UserPassesTestMixin` com `is_staff`, filtro por usuário |
| Messages framework             | Avisos de sucesso e erro após cada ação                                     |
| QuerySets                      | Filtros, busca com `Q`, `select_related`, `annotate`, paginação             |

## Perfis de usuário

| Perfil      | Como é identificado              | O que faz                                                                     |
| ----------- | -------------------------------- | ----------------------------------------------------------------------------- |
| Solicitante | Usuário comum (`is_staff=False`) | Abre chamados, acompanha e comenta os seus, fecha ou reabre quando resolvidos |
| Atendente   | `is_staff=True`                  | Vê todos os chamados, assume, comenta e muda o status; cadastra usuários e categorias |

Não há sistema de grupos nem permissões customizadas: a flag `is_staff` basta para separar solicitante de atendente.

O primeiro atendente é criado pelo terminal com `python manage.py createsuperuser` (que já define `is_staff=True`). A partir dele, todos os outros usuários são cadastrados pela interface. `is_superuser` não tem nenhum papel extra no app.

## Ciclo de vida de um chamado

```
            atendente assume           atendente resolve
 [Aberto] ───────────────────▶ [Em andamento] ───────────────▶ [Resolvido]
     ▲                                                          │      │
     │                    solicitante reabre                    │      │ solicitante confirma
     └──────────────────────────────────────────────────────────┘      ▼
                                                                   [Fechado]
```

As regras detalhadas de cada transição estão em [contracts.md](contracts.md#33-regras-de-status).

## Escopo

**Dentro do escopo**

- Landing page pública na raiz (`/`), apresentando o Ticketo e levando ao login
- Login e logout
- Atendentes cadastram e editam usuários (inclusive outros atendentes) e desativam contas
- Abrir, listar, ver e editar chamados
- Comentários em um chamado
- Atendente assumir um chamado e mudar o status
- Filtros por status e prioridade, busca por título e paginação na listagem
- Atendentes criam, renomeiam e excluem categorias

**Fora do escopo** (ideias para depois, se quiser continuar estudando)

- Django Admin
- Testes automatizados (a verificação é manual, pelo navegador)
- Cadastro público e recuperação de senha por e-mail
- Notificações por e-mail
- Anexos e upload de arquivos
- API REST (Django REST Framework)
- SLA, prazos e relatórios
- Frontend com framework JavaScript
- Deploy em produção

## Stack

- Python 3.12 ou 3.13
- Django 5.x
- PostgreSQL 17, rodando em Docker Compose no desenvolvimento
- `psycopg` 3 como driver do banco
- Templates do Django com CSS puro, sem framework de frontend
- Dependências Python: só `Django` e `psycopg[binary]`

## Estrutura do projeto

```
ticketo/
├── manage.py
├── requirements.txt
├── compose.yml             # PostgreSQL de desenvolvimento
├── .env.example            # variáveis de conexão com o banco
├── core/                   # settings.py, urls.py, wsgi.py
├── accounts/               # gestão de usuários (área do atendente)
│   ├── forms.py
│   ├── urls.py
│   ├── mixins.py           # StaffRequiredMixin
│   └── views.py
├── tickets/                # chamados e categorias
│   ├── forms.py
│   ├── models.py
│   ├── urls.py
│   ├── views.py
│   └── fixtures/categories.json
├── templates/
│   ├── base.html           # só o <head> (SEO, ícones, CSS)
│   ├── home.html           # landing page (rota /)
│   ├── partials/
│   ├── accounts/           # base.html: layout do login
│   └── tickets/            # base.html: layout da área logada (sidebar)
├── static/
│   ├── css/
│   └── assets/
└── specs/
    ├── overview.md         # este arquivo
    ├── contracts.md        # backend: models, regras, rotas
    ├── interfaces.md       # páginas e como usam as rotas
    └── tasks.md            # checklist de desenvolvimento
```

## Roteiro de construção

Cada fase termina com algo funcionando no navegador e introduz poucos conceitos novos.

| Fase                     | Entrega                                                                | Conceitos                                                           |
| ------------------------ | ---------------------------------------------------------------------- | ------------------------------------------------------------------- |
| 1. Setup                 | Projeto criado, Postgres no Docker, `base.html` renderizando           | `startproject`, `startapp`, settings, `DATABASES`, templates, static |
| 2. Models                | `Category`, `Ticket`, `Comment` com migrations e fixture de categorias | Models, `TextChoices`, `ForeignKey`, migrations, fixtures, shell    |
| 3. Autenticação e usuários | Login, logout e cadastro de usuários pelo atendente                  | `django.contrib.auth`, `UserCreationForm`, `UserPassesTestMixin`    |
| 4. CRUD de chamados      | Listar, criar, ver e editar chamados                                   | CBVs, ModelForm, `LoginRequiredMixin`, `get_queryset`               |
| 5. Interação             | Comentários, assumir chamado, mudar status                             | FBVs com `require_POST`, messages, regras de negócio no model       |
| 6. Listagem completa     | Filtros, busca e paginação                                             | QuerySets, `Q`, `Paginator`, query string                           |
| 7. Categorias            | Atendente cria, renomeia e exclui categorias                           | `annotate`, `on_delete=PROTECT`, `ProtectedError`                   |
| 8. Landing e acabamento  | Landing page pública em `/`, páginas de erro e revisão visual         | `TemplateView`, contexto de `user` no template, `{% url %}`         |

## Definição de pronto

O projeto está pronto quando:

1. Um atendente consegue cadastrar um solicitante e outro atendente.
2. O solicitante consegue entrar, abrir um chamado e acompanhar a conversa.
3. Um atendente consegue assumir, comentar e resolver esse chamado.
4. O solicitante consegue fechar ou reabrir o chamado resolvido.
5. Um solicitante nunca vê nem altera o chamado de outra pessoa, nem acessa as telas de usuários e categorias.
6. Um atendente consegue criar, renomear e excluir categorias sem chamados.
7. `python manage.py check` não aponta problemas e o roteiro de verificação manual de [tasks.md](tasks.md) passa por inteiro.
