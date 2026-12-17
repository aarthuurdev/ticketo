# AGENTS.md

Instruções para agentes de código (e pessoas) que forem trabalhar no Ticketo. Leia antes de alterar qualquer arquivo.

## O projeto

Ticketo é um help desk simples em Django, feito para **estudo**. O objetivo é praticar o básico do Django em um app pequeno e completo. Quando houver dúvida entre "mais completo" e "mais simples", escolha o mais simples.

## Fontes da verdade

As specs definem o comportamento. Não invente regra, campo, rota ou texto que não esteja nelas.

| Arquivo                                      | Use para                                                         |
| -------------------------------------------- | ---------------------------------------------------------------- |
| [specs/overview.md](specs/overview.md)       | Escopo, perfis, ciclo de vida, estrutura de pastas               |
| [specs/contracts.md](specs/contracts.md)     | Settings, models, regras de negócio, forms, rotas, admin, testes |
| [specs/interfaces.md](specs/interfaces.md)   | Templates, conteúdo de cada página, layout, cores                |
| [specs/tasks.md](specs/tasks.md)             | Ordem de implementação e o que já foi feito                      |
| [brand/README.md](brand/README.md)           | Uso do logo, ícones e metadados                                  |
| [static/css/style.css](static/css/style.css) | Vocabulário de classes CSS (no cabeçalho do arquivo)             |

Se o código e a spec divergirem, a spec vence. Se a spec estiver ambígua ou incompleta, pergunte em vez de decidir sozinho.

## Fluxo de trabalho

1. Pegue a próxima tarefa não marcada em [specs/tasks.md](specs/tasks.md), respeitando a ordem das fases.
2. Implemente só o que a tarefa pede.
3. Rode `python manage.py test` (e `python manage.py check` quando mexer em settings, urls ou models).
4. Marque a tarefa como `[x]` em `specs/tasks.md`.
5. Ao mudar um model, gere a migration (`python manage.py makemigrations`) e inclua-a no mesmo commit.

## Stack e restrições

- Python 3.12 ou 3.13, Django 5.x, SQLite.
- **Única dependência: Django.** Não adicione pacotes (DRF, crispy-forms, django-filter, htmx, Tailwind etc.).
- Model `User` padrão do Django. Não crie model de usuário customizado, grupos nem permissões customizadas: `is_staff` separa solicitante de atendente.
- Sem JavaScript obrigatório. Toda ação é um link (GET) ou um `<form method="post">` com `{% csrf_token %}`.
- Fora do escopo: e-mail, anexos, API REST, SLA, relatórios, deploy.

## Convenções de código

- **Idioma:** código (models, campos, views, nomes de rota, variáveis) em inglês. Textos exibidos ao usuário e caminhos de URL em português (`/chamados/novo/`).
- **Mensagens:** use exatamente os textos da spec ("Chamado #N aberto.", "Comentário adicionado." etc.).
- **Rotas:** sempre por nome com namespace (`tickets:detail`, `accounts:signup`). Nunca escreva URL fixa em template ou view; use `{% url %}`, `reverse` ou `get_absolute_url`.
- **Views:** CBVs para listar, ver, criar e editar; FBVs com `@login_required` + `@require_POST` para ações (comentar, assumir, mudar status).
- **Post/Redirect/Get:** todo POST bem-sucedido termina em `messages.success` + redirect.

## Regras de negócio

As regras ficam no model `Ticket` e no `TicketQuerySet`, **nunca** nas views nem nos templates:

- `Ticket.objects.visible_to(user)`: atendente vê tudo; solicitante vê só os seus.
- `can_edit`, `can_comment`, `can_assign`, `allowed_transitions`.
- `assign_to(user)` e `change_status(user, new_status)` validam, aplicam e salvam; se a validação falhar, levantam `PermissionDenied`.

Pontos que não podem quebrar:

- **Invariante:** `status == OPEN` se e somente se `assignee is None`.
- "Assumir" (`open → in_progress`) acontece só por `assign_to`, nunca por `change_status`. Por isso `allowed_transitions` não inclui `in_progress`.
- Reabrir (`resolved → open`) limpa o `assignee`. `closed` é estado final.
- Toda busca de chamado por `pk` parte de `visible_to(request.user)`. Chamado fora dele responde **404**, para não revelar que existe.

Convenções de resposta ([contracts.md §5.2](specs/contracts.md#52-convenções-de-resposta)):

| Situação                      | Resposta                               |
| ----------------------------- | -------------------------------------- |
| Anônimo em rota protegida     | redirect para `login?next=`            |
| Chamado não visível           | 404                                    |
| GET de ação não permitida     | 403                                    |
| POST de ação não permitida    | `messages.error` + redirect ao detalhe |
| Método errado em rota só-POST | 405                                    |

## Templates e CSS

- Todos os templates estendem `base.html` e preenchem `{% block title %}` e `{% block content %}`.
- Etiquetas de status e prioridade vêm dos partials `_status_badge.html` e `_priority_badge.html`.
- Os templates não repetem regras: botões de status saem de `transitions` e as permissões vêm de `can_*`, tudo calculado na view.
- O CSS em `static/css/style.css` já está pronto. Use as classes do vocabulário no cabeçalho do arquivo e evite criar classes novas ou CSS inline. Se precisar de uma classe nova, adicione-a no `style.css`, na seção correspondente.
- Logo e ícones: siga [brand/README.md](brand/README.md). Use os SVGs prontos de `static/assets/`; não recrie o logo com texto ou CSS.

## Testes

- Ficam em `tickets/tests/`, com `django.test.TestCase` e o `Client` de teste.
- Teste as regras direto no model (sem HTTP) e as convenções de resposta pelas views (`reverse` + status code).
- Toda regra nova ou alterada precisa de teste. Os critérios mínimos estão em [contracts.md §7](specs/contracts.md#7-critérios-de-aceite-testes).
- Não dê uma tarefa como concluída com testes falhando.

## Comandos

```bash
python manage.py runserver                 # servidor de desenvolvimento
python manage.py test                      # testes
python manage.py check                     # checagem de configuração
python manage.py makemigrations            # após mudar models
python manage.py migrate
python manage.py loaddata categories       # categorias iniciais
```

## Não faça

- Não adicione dependências além do Django.
- Não coloque regra de negócio em view ou template.
- Não altere as specs para justificar o código. Se a spec precisar mudar, proponha a mudança.
- Não edite migrations já aplicadas; crie uma nova.
- Não faça commit de `db.sqlite3`, `.venv/` ou `__pycache__/`.
- Não altere os arquivos de marca em `static/assets/` nem em `brand/`.
