# Ticketo — Interfaces (páginas)

Este documento define as páginas do app, o que cada uma mostra e quais rotas de [contracts.md](contracts.md#5-rotas) ela usa.

Todas as páginas são templates do Django renderizados no servidor. Não há JavaScript obrigatório: toda ação é um link (GET) ou um `<form method="post">` com `{% csrf_token %}`.

---

## 1. Mapa de navegação

```
 qualquer um ──▶ ┌──────────────┐
                 │ Landing  (/) │   (pública; logado vê "Ir para meus chamados")
                 └──────┬───────┘
                        │ "Entrar"
                        ▼
                 ┌──────────────┐
                 │    Login     │   (não há cadastro público)
                 └──────┬───────┘
                        │ login ok
                        ▼
                 ┌─────────────────────────────────────────────────┐
                 │               Lista de chamados                  │
                 └──────┬───────────────────────────────┬──────────┘
                        │ "Novo chamado"                │ clique no chamado
                        ▼                               ▼
                 ┌──────────────┐   salvar     ┌─────────────────────┐
                 │ Form chamado │ ───────────▶ │ Detalhe do chamado  │
                 │ (novo/editar)│ ◀─────────── │ comentar · assumir  │
                 └──────────────┘   "Editar"   │ mudar status        │
                                               └─────────────────────┘

 Só atendente, pelo menu:
   "Usuários"   ──▶ Lista de usuários ──▶ Form de usuário (novo/editar) · Redefinir senha
   "Categorias" ──▶ Lista de categorias ──▶ Form de categoria (nova/editar) · Excluir
```

---

## 2. Estrutura de templates

```
templates/
├── base.html                    # só o <head> (SEO, ícones, CSS) + {% block body %}
├── home.html                    # landing page (rota /); estende base.html
├── 403.html                     # acesso negado; estende base.html
├── 404.html                     # não encontrado; estende base.html
├── partials/
│   ├── _messages.html           # avisos do messages framework
│   ├── _status_badge.html       # etiqueta colorida de status
│   └── _priority_badge.html     # etiqueta colorida de prioridade
├── accounts/
│   ├── base.html                # layout do login (cartão + painel com ilustração)
│   ├── login.html               # estende accounts/base.html
│   ├── user_list.html           # estes três estendem tickets/base.html
│   ├── user_form.html           # usado para criar e editar
│   └── user_password.html
└── tickets/
    ├── base.html                # layout da área logada (sidebar, avisos, main)
    ├── ticket_list.html
    ├── ticket_form.html         # usado para criar e editar
    ├── ticket_detail.html
    ├── category_list.html
    └── category_form.html       # usado para criar e editar
```

Estáticos: um único `static/css/style.css` e os arquivos de marca em `static/assets/` (ver [§6](#6-marca-logo-ícones-e-metadados)).

---

## 3. Layouts

A landing page, o login, a área logada e as páginas de erro têm layouts diferentes. O que todas as páginas compartilham é só o `<head>`. Não há pasta de layouts: cada app tem o seu `base.html` dentro da própria pasta de templates.

### 3.1 `base.html`: só o `<head>`

`base.html` (na raiz de `templates/`) não tem header, menu nem `<main>`. Ele traz:

- `<html lang="pt-br">`, `<meta charset>`, `<meta name="viewport">`
- `<title>{% block title %}{% endblock %} · Ticketo</title>`
- o CSS (`static/css/style.css`)
- os ícones e metadados da [§6](#6-marca-logo-ícones-e-metadados), com `{% block og_title %}`
- `<body>{% block body %}{% endblock %}</body>`

Todas as páginas estendem `base.html`, direta ou indiretamente, e preenchem `{% block title %}`.

| Layout            | Template            | Estende     | Usado por                                                        |
| ----------------- | ------------------- | ----------- | ---------------------------------------------------------------- |
| Landing page      | `home.html`         | `base.html` | `/` ([§4.0](#40-landing-page))                                   |
| Páginas de erro   | `403.html`, `404.html` | `base.html` | erros com `DEBUG = False` ([§4.7](#47-páginas-de-erro))       |
| Login             | `accounts/base.html`  | `base.html` | `accounts/login.html` ([§4.1](#41-login))                      |
| Área logada       | `tickets/base.html`   | `base.html` | `tickets/*.html` e `accounts/user_*.html` (todas as rotas em `/chamados/`) |

- `home.html`, `403.html` e `404.html` estendem `base.html` direto e preenchem `{% block body %}` com o próprio layout.
- `accounts/base.html` e `tickets/base.html` preenchem `{% block body %}` e abrem um `{% block content %}`, que as páginas de cada área preenchem.
- As telas de usuários ficam em `templates/accounts/`, mas estão na área logada (`/chamados/usuarios/`), então estendem `tickets/base.html`, não `accounts/base.html`.

### 3.2 Área logada (`tickets/base.html`)

Sidebar fixa à esquerda, em cor de contraste, e o conteúdo à direita.

```
┌──────────────────┬──────────────────────────────────────────────┐
│ [logo] Ticketo   │ ✔ Chamado #12 aberto.                (aviso) │
│                  ├──────────────────────────────────────────────┤
│ Chamados         │                                              │
│ Novo chamado     │                                              │
│ Usuários         │             {% block content %}              │
│ Categorias       │                                              │
│                  │                                              │
│ ──────────────── │                                              │
│ ana [Atendente]  │                                              │
│ Sair             │                                              │
└──────────────────┴──────────────────────────────────────────────┘
```

| Elemento        | Regra                                                                                  | Rota                    |
| --------------- | -------------------------------------------------------------------------------------- | ----------------------- |
| Logo "Ticketo"  | link para a landing page                                                               | `home`                  |
| "Chamados"      | sempre                                                                                 | `tickets:list`          |
| "Novo chamado"  | sempre                                                                                 | `tickets:create`        |
| "Usuários"      | só se `user.is_staff`                                                                  | `accounts:user_list`    |
| "Categorias"    | só se `user.is_staff`                                                                  | `tickets:category_list` |
| Nome do usuário | no pé da sidebar; etiqueta "Atendente" se `user.is_staff`                              | —                       |
| "Sair"          | botão dentro de `<form method="post">`, no pé da sidebar                               | `logout`                |
| Avisos          | `{% include "partials/_messages.html" %}`, cor por `message.tags` (`success`, `error`) | —                       |

Estrutura:

```django
<div class="app-shell">
  <aside class="sidebar">
    <a class="brand" href="{% url 'home' %}">…</a>
    <nav class="site-nav">…links .nav-link…</nav>
    <div class="nav-user">…nome, etiqueta e form "Sair" (.nav-logout)…</div>
  </aside>
  <main class="site-main">
    <div class="container">
      {% include "partials/_messages.html" %}
      {% block content %}{% endblock %}
    </div>
  </main>
</div>
```

- Todas as rotas que usam este layout exigem login, então não há versão para anônimo.
- Cor da sidebar: fundo Tinta (`#1F1B2D`) e texto branco. Como é fundo escuro, o logo usa `ticketo-symbol-white.svg` e o link ativo usa Carbono claro (`#A898FF`), nunca Carbono ([§6](#6-marca-logo-ícones-e-metadados)).
- O link da seção atual recebe `aria-current="page"`.
- No celular (~375px), a sidebar vira uma barra no topo, acima do conteúdo, só com CSS (sem JavaScript).
- CSS: classes novas `.app-shell` e `.sidebar`, numa seção própria do `style.css`. Dentro da sidebar, `.brand`, `.site-nav`, `.nav-link`, `.nav-user`, `.nav-user__name` e `.nav-logout` são reaproveitadas, com regras `.sidebar …` para o fundo escuro.

### 3.3 Login (`accounts/base.html`)

Sem sidebar, sem header, sem menu e sem avisos. Layout de dois lados: o cartão à esquerda e, à direita, um painel decorativo.

```
┌───────────────────────────────┬───────────────────────────────┐
│                               │ ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ │
│   ┌ [logo] Ticketo ───────┐   │ ░░░   ┌ #11 ─────────┐   ░░░░ │
│   │ Entrar                │   │ ░░░ ┌ #12 ───────────┐   ░░░░ │
│   │ …                     │   │ ░░░ │ (ilustração)   │   ░░░░ │
│   └───────────────────────┘   │ ░░░ └────────────────┘ ✔ ░░░░ │
│                               │ ░░░░░░░░░░ Carbono ░░░░░░░░░░ │
└───────────────────────────────┴───────────────────────────────┘
```

```django
<main class="auth">
  <div class="auth-panel">
    <div class="ticket auth-card">
      <a class="brand" href="{% url 'home' %}">…</a>
      {% block content %}{% endblock %}
    </div>
  </div>
  <div class="auth-aside">
    <img src="{% static 'assets/illustrations/login-aside.svg' %}" alt="" …>
  </div>
</main>
```

- O logo no topo do cartão leva de volta à landing page.
- Lado direito (`.auth-aside`): fundo Carbono com textura de pontinhos (só CSS) e a ilustração `assets/illustrations/login-aside.svg`, uma pilha de canhotos de chamado. É decorativa: `alt=""` e nenhum texto que o usuário precise ler.
- A partir de 960px a tela se divide em duas colunas iguais e o cartão fica centralizado na esquerda. Abaixo disso o painel some (só CSS) e fica só o cartão, no topo.

---

## 4. Páginas

### 4.0 Landing page

|              |                                                |
| ------------ | ---------------------------------------------- |
| URL          | `/`                                            |
| Template     | `home.html`                                    |
| Acesso       | público (anônimo e logado)                     |
| Rotas usadas | `home`, `login`, `tickets:list`                |

```
┌────────────────────────────────────────────────────────────────┐
│ [logo] Ticketo                                       Entrar    │
├────────────────────────────────────────────────────────────────┤
│  CHAMADOS DE SUPORTE                                           │
│  Abra, acompanhe e resolva chamados em um só lugar.            │
│  Descreva o problema, converse com o atendente e confirme      │
│  quando estiver tudo certo.                                    │
│                                   [Entrar]                     │
│                                                                │
│  Como funciona                                                 │
│  ┌ 1. Abra ──────┐ ┌ 2. Acompanhe ──┐ ┌ 3. Resolva ──────┐     │
│  │ Descreva o    │ │ Um atendente   │ │ Confirme e feche,│     │
│  │ problema.     │ │ assume e comenta│ │ ou reabra.       │     │
│  └───────────────┘ └────────────────┘ └──────────────────┘     │
│                                                                │
│  Não tem conta? Peça a um atendente.                           │
└────────────────────────────────────────────────────────────────┘
```

- Estende `base.html` direto e preenche `{% block body %}` com um layout próprio: não tem a sidebar da área logada nem os avisos.
- Header próprio (`.site-header > .container`): o logo (`.brand`, link para `home`) e, para anônimo, o link "Entrar" (`login`). Logado vê só o logo; a entrada é pelo botão principal.
- Conteúdo dentro de `<main class="site-main"><div class="container">`.
- Usa a mesma tela para anônimo e logado; só o botão principal muda (ver abaixo). Não há redirect automático para quem está logado.
- A view é um `TemplateView`, sem lógica. O template só lê `user.is_authenticated`, que já vem no contexto.
- Título (`{% block title %}`): "Chamados de suporte". `{% block og_title %}` não precisa ser sobrescrito.
- Bloco principal (`.hero`): `.eyebrow` "Chamados de suporte", `h1` "Abra, acompanhe e resolva chamados em um só lugar.", texto de apoio e o botão principal.
- Botão principal (`.btn .btn--primary`):

  | Quem vê   | Texto                  | Rota           |
  | --------- | ---------------------- | -------------- |
  | anônimo   | "Entrar"               | `login`        |
  | logado    | "Ir para meus chamados" | `tickets:list` |

- "Como funciona" (`.steps`): três passos (`.step`) numerados: "Abra" (o solicitante descreve o problema), "Acompanhe" (um atendente assume e conversa por comentários), "Resolva" (o solicitante confirma e fecha, ou reabre se o problema voltar).
- Para anônimo, um texto final (`.muted`): "Não tem conta? Peça a um atendente." (sem link: não há cadastro público).
- Sem imagens novas nem JavaScript. Se usar o logo, use os SVGs de `static/assets/logo/` ([§6](#6-marca-logo-ícones-e-metadados)).

### 4.1 Login

|              |                           |
| ------------ | ------------------------- |
| URL          | `/contas/login/`          |
| Template     | `accounts/login.html`     |
| Acesso       | público                   |
| Rotas usadas | `login` (GET e POST)      |

- Estende `accounts/base.html` ([§3.3](#33-login-accountsbasehtml)) e preenche `{% block content %}`. O cartão (`.auth > .ticket.auth-card`) e o logo vêm do layout.
- A `LoginView` recebe `template_name="accounts/login.html"` (não usa o caminho padrão `registration/login.html`).
- Campos: usuário e senha (`AuthenticationForm` do Django).
- Erro de credencial: mensagem do form acima dos campos.
- Mantém o `next` em um `<input type="hidden">` para voltar à página que o usuário tentou abrir.
- Rodapé do cartão (`.auth-card__footer`): "Não tem conta? Peça a um atendente." (sem link: não há cadastro público).

### 4.2 Lista de chamados

|              |                                                                      |
| ------------ | -------------------------------------------------------------------- |
| URL          | `/chamados/`                                                         |
| Template     | `tickets/ticket_list.html`                                           |
| Acesso       | logado                                                               |
| Rotas usadas | `tickets:list` (GET com filtros), `tickets:create`, `tickets:detail` |

```
┌────────────────────────────────────────────────────────────────────────────┐
│ Chamados                                      [+ Novo chamado]             │
│                                                                            │
│ [buscar título...]  [Status ▾]  [Prioridade ▾]  [Filtrar] Limpar           │
│                                                                            │
│  #   Título                 Categoria  Prioridade  Status       Atualizado │
│  12  Impressora não liga    Hardware   ● Alta      ● Aberto     há 2 h     │
│  11  Sem acesso ao e-mail   Acesso     ● Média     ● Em andam.  ontem      │
│  ...                                                                       │
│                                                                            │
│                    « Anterior   Página 1 de 3   Próxima »                  │
└────────────────────────────────────────────────────────────────────────────┘
```

- Título da página: "Meus chamados" para solicitante, "Todos os chamados" para atendente.
- Filtros: `<form method="get">` com `filter_form`. Os valores escolhidos continuam selecionados após filtrar. "Limpar" é um link para `/chamados/` sem query string.
- Tabela: uma linha por chamado; o título é link para `tickets:detail`. Atendente vê também as colunas "Solicitante" e "Responsável".
- Status e prioridade usam os partials de etiqueta.
- "Atualizado" usa o filtro `|timesince`.
- Paginação: links "Anterior"/"Próxima" mantendo os filtros (`?{{ querystring }}&page=N`). Some quando há só uma página.
- Lista vazia: "Nenhum chamado encontrado." e, para solicitante sem nenhum chamado, um botão "Abrir meu primeiro chamado".

### 4.3 Form de chamado (novo e editar)

|              |                                                   |
| ------------ | ------------------------------------------------- |
| URL          | `/chamados/novo/` e `/chamados/<pk>/editar/`      |
| Template     | `tickets/ticket_form.html`                        |
| Acesso       | logado; editar só se `can_edit` (senão 403)       |
| Rotas usadas | `tickets:create` ou `tickets:update` (GET e POST) |

- Título: "Novo chamado" ou "Editar chamado #N" (o template sabe qual é pelo `object` no contexto).
- Campos, nesta ordem: título, categoria (select), prioridade (select), descrição (textarea).
- Botões: "Salvar" (submit) e "Cancelar" (link para a lista, ou para o detalhe quando editando).
- Erros de validação aparecem abaixo de cada campo; os valores digitados são mantidos.
- Sucesso: vai para o detalhe do chamado com o aviso correspondente.

### 4.4 Detalhe do chamado

|              |                                                                                                  |
| ------------ | ------------------------------------------------------------------------------------------------ |
| URL          | `/chamados/<pk>/`                                                                                |
| Template     | `tickets/ticket_detail.html`                                                                     |
| Acesso       | logado e chamado visível (senão 404)                                                             |
| Rotas usadas | `tickets:detail`, `tickets:update`, `tickets:comment`, `tickets:assign`, `tickets:change_status` |

```
┌────────────────────────────────────────────────────────────────┐
│ ← Voltar para chamados                                         │
│                                                                │
│ #12 Impressora não liga                           [Editar]     │
│ ● Aberto   ● Alta   Hardware                                   │
│ Aberto por joao em 17/12/2026 14:30 · Responsável: —           │
│                                                                │
│ ┌ Descrição ─────────────────────────────────────────────────┐ │
│ │ A impressora do 2º andar não liga desde hoje cedo...       │ │
│ └────────────────────────────────────────────────────────────┘ │
│                                                                │
│ Ações:  [Assumir chamado]                                      │
│                                                                │
│ Comentários (2)                                                │
│  ana (Atendente) · há 1 h                                      │
│  Já verificou se está na tomada?                               │
│  joao · há 30 min                                              │
│  Sim, está.                                                    │
│                                                                │
│ [ escreva um comentário...                              ]      │
│                                                  [Comentar]    │
└────────────────────────────────────────────────────────────────┘
```

**Cabeçalho**

- Número, título, etiquetas de status e prioridade, categoria.
- Solicitante, data de abertura (`|date:"d/m/Y H:i"`) e responsável ("—" quando vazio).
- Botão "Editar" (link para `tickets:update`) só quando `can_edit`.

**Descrição**

- Texto com `|linebreaks` para preservar parágrafos.

**Ações:** cada botão é um `<form method="post">` separado. A área mostra só o que o usuário pode fazer agora:

| Situação      | Quem vê               | Botão                    | Rota                    | Campo enviado     |
| ------------- | --------------------- | ------------------------ | ----------------------- | ----------------- |
| `open`        | atendente             | "Assumir chamado"        | `tickets:assign`        | —                 |
| `in_progress` | atendente responsável | "Marcar como resolvido"  | `tickets:change_status` | `status=resolved` |
| `resolved`    | solicitante           | "Confirmar e fechar"     | `tickets:change_status` | `status=closed`   |
| `resolved`    | solicitante           | "Reabrir"                | `tickets:change_status` | `status=open`     |
| `closed`      | ninguém               | texto "Chamado fechado." | —                       | —                 |

Os botões de status são gerados a partir de `transitions` no contexto; o template não repete as regras.

**Comentários**

- Lista em ordem cronológica: autor (com etiqueta "Atendente" se `is_staff`), tempo relativo e texto com `|linebreaks`.
- Sem comentários: "Nenhum comentário ainda."
- Form de comentário (`comment_form`, POST para `tickets:comment`) só quando `can_comment`. Em chamado fechado, no lugar do form: "Chamado fechado. Não é possível comentar."

### 4.5 Usuários (só atendente)

**Lista**

|              |                                                                                |
| ------------ | ------------------------------------------------------------------------------ |
| URL          | `/chamados/usuarios/`                                                          |
| Template     | `accounts/user_list.html`                                                      |
| Acesso       | atendente (solicitante recebe 403)                                             |
| Rotas usadas | `accounts:user_list`, `accounts:user_create`, `accounts:user_update`, `accounts:user_password` |

```
┌────────────────────────────────────────────────────────────────────────────┐
│ Usuários                                          [+ Novo usuário]         │
│                                                                            │
│  Usuário   E-mail             Perfil        Conta     Último acesso        │
│  ana       ana@empresa.com    [Atendente]   Ativa     há 2 h   Editar Senha│
│  joao      joao@empresa.com   Solicitante   Ativa     ontem    Editar Senha│
│  maria     maria@empresa.com  Solicitante   Inativa   nunca    Editar Senha│
└────────────────────────────────────────────────────────────────────────────┘
```

- Tabela `.table` dentro de `.table-wrap`, ordenada por usuário.
- Perfil: etiqueta `.badge--staff` "Atendente" ou o texto "Solicitante".
- Conta: "Ativa" ou "Inativa" (`.muted`).
- Último acesso: `last_login|timesince` com "há", ou "nunca".
- Ações por linha: link "Editar" (`accounts:user_update`) e link "Senha" (`accounts:user_password`).

**Form de usuário (novo e editar)**

|              |                                                                  |
| ------------ | ---------------------------------------------------------------- |
| URL          | `/chamados/usuarios/novo/` e `/chamados/usuarios/<pk>/editar/`   |
| Template     | `accounts/user_form.html`                                        |
| Rotas usadas | `accounts:user_create` ou `accounts:user_update` (GET e POST)    |

- Título: "Novo usuário" ou "Editar usuário <username>" (pelo `object` no contexto).
- Novo: usuário, e-mail, "Atendente" (checkbox), senha e confirmação. As regras de senha do Django aparecem como ajuda (`.helptext`).
- Editar: usuário, e-mail, "Atendente" e "Conta ativa". Ao editar a si mesmo, os dois checkboxes aparecem desabilitados, com a ajuda "Você não pode alterar o próprio perfil nem desativar a própria conta."
- Botões: "Salvar" e "Cancelar" (link para a lista de usuários).

**Redefinir senha**

|              |                                         |
| ------------ | --------------------------------------- |
| URL          | `/chamados/usuarios/<pk>/senha/`        |
| Template     | `accounts/user_password.html`           |
| Rotas usadas | `accounts:user_password` (GET e POST)   |

- Título: "Redefinir senha de <username>".
- Campos do `SetPasswordForm`: nova senha e confirmação.
- Botões: "Salvar" e "Cancelar" (link para a lista de usuários).

### 4.6 Categorias (só atendente)

**Lista**

|              |                                                                                          |
| ------------ | ---------------------------------------------------------------------------------------- |
| URL          | `/chamados/categorias/`                                                                  |
| Template     | `tickets/category_list.html`                                                             |
| Acesso       | atendente (solicitante recebe 403)                                                       |
| Rotas usadas | `tickets:category_list`, `tickets:category_create`, `tickets:category_update`, `tickets:category_delete` |

```
┌──────────────────────────────────────────────────────────────┐
│ Categorias                              [+ Nova categoria]   │
│                                                              │
│  Nome        Chamados                                        │
│  Acesso      12          Editar   em uso                     │
│  Hardware    5           Editar   em uso                     │
│  Rede        0           Editar   [Excluir]                  │
└──────────────────────────────────────────────────────────────┘
```

- Coluna "Chamados" com `ticket_count`.
- "Excluir" é um `<form method="post">` para `tickets:category_delete` com um `.btn--sm`, mostrado só quando `ticket_count == 0`. Com chamados, aparece o texto "em uso" (`.muted`). A view continua validando, mesmo que o botão não apareça.
- Lista vazia: "Nenhuma categoria cadastrada."

**Form de categoria (nova e editar)**

|              |                                                                         |
| ------------ | ----------------------------------------------------------------------- |
| URL          | `/chamados/categorias/nova/` e `/chamados/categorias/<pk>/editar/`      |
| Template     | `tickets/category_form.html`                                            |
| Rotas usadas | `tickets:category_create` ou `tickets:category_update` (GET e POST)     |

- Título: "Nova categoria" ou "Editar categoria".
- Campo: nome. Nome repetido mostra o erro abaixo do campo.
- Botões: "Salvar" e "Cancelar" (link para a lista de categorias).

### 4.7 Páginas de erro

| Template   | Quando aparece                                                                    | Conteúdo                                                      |
| ---------- | --------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| `403.html` | Ação não permitida em página GET, ou solicitante em tela do atendente             | "Você não tem permissão para fazer isso." + link para a lista |
| `404.html` | Chamado inexistente ou de outra pessoa; usuário ou categoria inexistente          | "Página não encontrada." + link para a lista                  |

Os dois estendem `base.html` direto e preenchem `{% block body %}` com um layout próprio: um header simples (`.site-header > .container` só com o `.brand`, link para `home`) e `<main class="site-main"><div class="container">` com o `.error-page`. Não usam a sidebar, porque podem aparecer para anônimo. Só são usados com `DEBUG = False`; em desenvolvimento o Django mostra a página de debug.

---

## 5. Visual

- CSS puro em `static/css/style.css`, carregado no `base.html` com `{% load static %}`.
- Tipografia: Geist (texto e títulos) e Geist Mono (números e rótulos), carregadas do Google Fonts no `style.css`, com fontes do sistema como fallback (tokens `--font-sans` e `--font-mono`).
- Layout de coluna única, largura máxima de ~960px, centralizado.
- Tabela e formulários legíveis no celular (a tabela rola na horizontal em telas pequenas).
- Cores das etiquetas (uma classe CSS por valor, ex.: `badge--open`, `badge--high`):

| Status       | Cor     | Prioridade | Cor      |
| ------------ | ------- | ---------- | -------- |
| Aberto       | azul    | Baixa      | cinza    |
| Em andamento | amarelo | Média      | laranja  |
| Resolvido    | verde   | Alta       | vermelho |
| Fechado      | cinza   |            |          |

- Avisos: verde para `success`, vermelho para `error`.

---

## 6. Marca: logo, ícones e metadados

Os arquivos de marca que o site usa ficam em `static/assets/`:

| Pasta    | Arquivos principais                                                                 | Uso                                       |
| -------- | ----------------------------------------------------------------------------------- | ----------------------------------------- |
| `logo/`  | `ticketo-symbol.svg`, `ticketo-symbol-small.svg` (até ~32 px)                       | Símbolo; vai na sidebar e nos headers     |
|          | `ticketo-horizontal.svg`, `-white`, `-on-dark`, `-black`, `-mono-carbon`            | Lockup horizontal (símbolo + nome)        |
|          | `ticketo-stacked*.svg`, `ticketo-wordmark*.svg`, `png/`                             | Lockup empilhado, só o nome, PNGs         |
| `icons/` | `favicon.ico`, `favicon.svg`, `apple-touch-icon.png`, `icon-192/512.png`, `maskable-512.png`, `site.webmanifest` | Favicon, iOS e PWA |
| `og/`    | `og-image.png` (1200×630)                                                           | Prévia de link (Open Graph / Twitter)     |
| `illustrations/` | `login-aside.svg` (560×520, fundo transparente)                             | Lado direito do login ([§3.3](#33-login-accountsbasehtml)) |

**Logo (`.brand`).** Aparece na sidebar da área logada (com `ticketo-symbol-white.svg`, por causa do fundo escuro), no header da landing page e das páginas de erro e no cartão do login. O CSS espera `.brand img` com 28 px. O `alt=""` é intencional: o texto "Ticketo" ao lado já nomeia o link.

```django
<a class="brand" href="{% url 'home' %}">
  <img src="{% static 'assets/logo/ticketo-symbol.svg' %}" alt="" width="28" height="28">
  Ticketo
</a>
```

**`<head>` do `base.html`.** Ícones e metadados, colados direto no `base.html` (e não num `{% include %}`, porque o `{% block og_title %}` só pode ser sobrescrito se estiver no template pai):

```django
<link rel="icon" href="{% static 'assets/icons/favicon.ico' %}" sizes="48x48">
<link rel="icon" href="{% static 'assets/icons/favicon.svg' %}" type="image/svg+xml">
<link rel="apple-touch-icon" href="{% static 'assets/icons/apple-touch-icon.png' %}">
<link rel="manifest" href="{% static 'assets/icons/site.webmanifest' %}">
<meta name="theme-color" content="#4a2fbf">

<meta property="og:type" content="website">
<meta property="og:site_name" content="Ticketo">
<meta property="og:title" content="{% block og_title %}Ticketo — chamados de suporte{% endblock %}">
<meta property="og:description" content="Abra, acompanhe e resolva chamados de suporte em um só lugar.">
<meta property="og:image" content="{{ request.scheme }}://{{ request.get_host }}{% static 'assets/og/og-image.png' %}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Logo do Ticketo ao lado de um chamado em andamento com comentários.">
<meta name="twitter:card" content="summary_large_image">
```

**Cores da marca**

| Nome          | HEX       | Uso                                                  |
| ------------- | --------- | ---------------------------------------------------- |
| Carbono       | `#4A2FBF` | Cor da marca, símbolo, links e botão primário        |
| Tinta         | `#1F1B2D` | Texto e wordmark                                     |
| Papel         | `#F3F2F7` | Fundo padrão                                         |
| Carbono suave | `#ECE8FB` | Áreas de destaque                                    |
| Carbono claro | `#A898FF` | Só sobre fundo escuro: link ativo da sidebar (ainda não está no CSS) |

**Regras de uso**

- Use sempre os SVGs prontos. Não recrie o logo com texto ou CSS, não gire, distorça nem aplique sombra ou gradiente.
- Não use carbono sobre tinta ou preto: em fundo escuro, use a versão `-white` ou `-on-dark`.
- Tamanho mínimo: símbolo a 16 px (abaixo de 32 px, use `ticketo-symbol-small.svg`); lockup horizontal a 20 px de altura.
