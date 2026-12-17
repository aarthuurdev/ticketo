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
├── base.html                    # layout comum
├── home.html                    # landing page (rota /)
├── 403.html                     # acesso negado
├── 404.html                     # não encontrado
├── partials/
│   ├── _messages.html           # avisos do messages framework
│   ├── _status_badge.html       # etiqueta colorida de status
│   └── _priority_badge.html     # etiqueta colorida de prioridade
├── registration/
│   └── login.html
├── accounts/
│   ├── user_list.html
│   ├── user_form.html           # usado para criar e editar
│   └── user_password.html
└── tickets/
    ├── ticket_list.html
    ├── ticket_form.html         # usado para criar e editar
    ├── ticket_detail.html
    ├── category_list.html
    └── category_form.html       # usado para criar e editar
```

Estáticos: um único `static/css/style.css` e os arquivos de marca em `static/assets/` (ver [§6](#6-marca-logo-ícones-e-metadados)).

---

## 3. Layout base (`base.html`)

Todas as páginas estendem `base.html` e preenchem `{% block title %}` e `{% block content %}`.

```
┌─────────────────────────────────────────────────────────────────┐
│ [logo] Ticketo  Chamados  Novo chamado  Usuários  Categorias     │
│                                          ana [Atendente] [Sair] │
├─────────────────────────────────────────────────────────────────┤
│ ✔ Chamado #12 aberto.                                   (aviso) │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│                    {% block content %}                          │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

| Elemento        | Regra                                                                                  | Rota             |
| --------------- | -------------------------------------------------------------------------------------- | ---------------- |
| Logo "Ticketo"  | link para a landing page                                                               | `home`           |
| "Chamados"      | só logado                                                                              | `tickets:list`   |
| "Novo chamado"  | só logado                                                                              | `tickets:create` |
| Nome do usuário | só logado; etiqueta "Atendente" se `user.is_staff`                                     | —                |
| "Usuários"      | só se `user.is_staff`                                                                  | `accounts:user_list`    |
| "Categorias"    | só se `user.is_staff`                                                                  | `tickets:category_list` |
| "Sair"          | botão dentro de `<form method="post">`                                                 | `logout`         |
| Avisos          | `{% include "partials/_messages.html" %}`, cor por `message.tags` (`success`, `error`) | —                |

Anônimo vê só o logo e o link "Entrar" (`login`). O link da seção atual recebe `aria-current="page"`.

O `<head>` do `base.html` traz os ícones e metadados da [§6](#6-marca-logo-ícones-e-metadados).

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

- Estende `base.html` e usa a mesma tela para anônimo e logado; só o botão principal muda (ver abaixo). Não há redirect automático para quem está logado.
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
| Template     | `registration/login.html` |
| Acesso       | público                   |
| Rotas usadas | `login` (GET e POST)      |

- Campos: usuário e senha (`AuthenticationForm` do Django).
- Erro de credencial: mensagem do form acima dos campos.
- Mantém o `next` em um `<input type="hidden">` para voltar à página que o usuário tentou abrir.
- Layout de canhoto: `<div class="auth"><div class="ticket auth-card">…</div></div>`.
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

Os dois estendem `base.html`. Só são usados com `DEBUG = False`; em desenvolvimento o Django mostra a página de debug.

---

## 5. Visual

- CSS puro em `static/css/style.css`, carregado no `base.html` com `{% load static %}`.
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
| `logo/`  | `ticketo-symbol.svg`, `ticketo-symbol-small.svg` (até ~32 px)                       | Símbolo; o principal vai no header        |
|          | `ticketo-horizontal.svg`, `-white`, `-on-dark`, `-black`, `-mono-carbon`            | Lockup horizontal (símbolo + nome)        |
|          | `ticketo-stacked*.svg`, `ticketo-wordmark*.svg`, `png/`                             | Lockup empilhado, só o nome, PNGs         |
| `icons/` | `favicon.ico`, `favicon.svg`, `apple-touch-icon.png`, `icon-192/512.png`, `maskable-512.png`, `site.webmanifest` | Favicon, iOS e PWA |
| `og/`    | `og-image.png` (1200×630)                                                           | Prévia de link (Open Graph / Twitter)     |

**Header.** O CSS espera `.brand img` com 28 px. O `alt=""` é intencional: o texto "Ticketo" ao lado já nomeia o link.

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
| Carbono claro | `#A898FF` | Só sobre fundo escuro (ainda não está no CSS)        |

**Regras de uso**

- Use sempre os SVGs prontos. Não recrie o logo com texto ou CSS, não gire, distorça nem aplique sombra ou gradiente.
- Não use carbono sobre tinta ou preto: em fundo escuro, use a versão `-white` ou `-on-dark`.
- Tamanho mínimo: símbolo a 16 px (abaixo de 32 px, use `ticketo-symbol-small.svg`); lockup horizontal a 20 px de altura.
