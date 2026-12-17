<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="static/assets/logo/ticketo-horizontal-on-dark.svg">
    <img src="static/assets/logo/ticketo-horizontal.svg" alt="Ticketo" height="64">
  </picture>
</p>

<p align="center">
  <strong>Do chamado aberto ao fechado, sem complicação.</strong><br>
  Um help desk simples para abrir, acompanhar e resolver chamados de suporte.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/Django-5.x-092E20?style=for-the-badge&logo=django&logoColor=white" alt="Django 5.x">
  <img src="https://img.shields.io/badge/PostgreSQL-17-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL 17">
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker Compose">
  <img src="https://img.shields.io/badge/HTML5-templates%20Django-E34F26?style=for-the-badge&logo=html5&logoColor=white" alt="HTML5">
  <img src="https://img.shields.io/badge/CSS3-puro-1572B6?style=for-the-badge&logo=css3&logoColor=white" alt="CSS3">
</p>

<p align="center">
  <img src="static/assets/og/og-image.png" alt="Ticketo: logo ao lado de um chamado em andamento com comentários" width="840">
</p>

---

## Sobre o projeto

O **Ticketo** é um sistema web de chamados. Alguém da equipe tem um problema (a impressora não liga, o e-mail não abre) e abre um chamado. Um atendente assume, os dois conversam por comentários até resolver, e quem abriu confirma que está tudo certo e fecha. Se o problema voltar, o chamado é reaberto.

É um projeto de estudo de Django: pequeno, completo e feito para praticar o básico do framework, de models e QuerySets a autenticação, autorização e templates.

> **Status:** em construção. Especificações, identidade visual e CSS prontos; o código está sendo escrito fase a fase, conforme o [checklist de desenvolvimento](specs/tasks.md).

## Funcionalidades

### Para quem abre chamados

- **Abrir chamados** com título, categoria, prioridade e descrição
- **Acompanhar** os próprios chamados numa lista com etiquetas coloridas de status e prioridade
- **Conversar** com o atendente por comentários, em ordem cronológica
- **Editar** o chamado enquanto ninguém o assumiu
- **Confirmar e fechar** o chamado resolvido, ou **reabrir** se o problema voltou
- **Privacidade:** cada pessoa vê só os próprios chamados

### Para atendentes

- **Ver todos os chamados**, com colunas de solicitante e responsável
- **Assumir** um chamado aberto e **marcar como resolvido**
- **Cadastrar usuários** (solicitantes e outros atendentes), editar, desativar contas e redefinir senhas
- **Gerenciar categorias:** criar, renomear e excluir as que não têm chamados

### Para todo mundo

- **Busca** por título e descrição, **filtros** por status e prioridade e **paginação**
- **Avisos** de sucesso e erro depois de cada ação
- **Funciona sem JavaScript:** toda ação é um link ou um formulário
- **Responsivo:** a lista e os formulários funcionam no celular

## Como funciona um chamado

```
            atendente assume           atendente resolve
 [Aberto] ───────────────────▶ [Em andamento] ───────────────▶ [Resolvido]
     ▲                                                          │      │
     │                    solicitante reabre                    │      │ solicitante confirma
     └──────────────────────────────────────────────────────────┘      ▼
                                                                   [Fechado]
```

| Status       | Quem age                | O que pode acontecer                  |
| ------------ | ----------------------- | ------------------------------------- |
| Aberto       | qualquer atendente      | assumir                               |
| Em andamento | o atendente responsável | marcar como resolvido                 |
| Resolvido    | quem abriu o chamado    | confirmar e fechar, ou reabrir        |
| Fechado      | ninguém                 | estado final, sem novos comentários   |

## Perfis

| Perfil      | Quem é                          | Como entra                                                       |
| ----------- | ------------------------------- | ---------------------------------------------------------------- |
| Solicitante | quem precisa de suporte         | cadastrado por um atendente                                      |
| Atendente   | quem resolve os chamados        | cadastrado por outro atendente; o primeiro, pelo `createsuperuser` |

Não há cadastro público nem Django Admin: tudo acontece dentro da área logada.

## Identidade visual

<img src="static/assets/logo/ticketo-symbol.svg" alt="Símbolo do Ticketo" width="72" align="right">

**Picote T.** O símbolo é um canhoto de chamado: a linha picotada com os dois recortes laterais vira a barra de um T. A mesma linha aparece na interface, no cartão do chamado, no login e nas páginas de erro. A direção visual é "papel carbono": cartões brancos sobre papel lilás, números em fonte mono de impressora e o roxo do papel carbono como cor da marca.

| Lockup horizontal | Lockup empilhado | Ícones de app |
| :---: | :---: | :---: |
| <img src="static/assets/logo/ticketo-horizontal.svg" alt="Lockup horizontal" height="48"> | <img src="static/assets/logo/ticketo-stacked.svg" alt="Lockup empilhado" height="96"> | <img src="static/assets/icons/apple-touch-icon.png" alt="Ícone iOS" height="64"> <img src="static/assets/icons/maskable-512.png" alt="Ícone Android" height="64"> |

**Cores**

![Carbono](https://img.shields.io/badge/Carbono-%234A2FBF-4A2FBF?style=for-the-badge)
![Tinta](https://img.shields.io/badge/Tinta-%231F1B2D-1F1B2D?style=for-the-badge)
![Papel](https://img.shields.io/badge/Papel-%23F3F2F7-F3F2F7?style=for-the-badge&labelColor=E2E0EA)
![Carbono suave](https://img.shields.io/badge/Carbono%20suave-%23ECE8FB-ECE8FB?style=for-the-badge&labelColor=D9D2F7)
![Carbono claro](https://img.shields.io/badge/Carbono%20claro-%23A898FF-A898FF?style=for-the-badge)

**Tipografia:** Schibsted Grotesk (texto e títulos) e Martian Mono (números e rótulos).

**Assets incluídos** em [`static/assets/`](static/assets/):

| Pasta | Conteúdo |
| --- | --- |
| [`logo/`](static/assets/logo/) | Símbolo, lockups horizontal e empilhado, wordmark, versões de uma cor e para fundo escuro, em SVG e PNG |
| [`icons/`](static/assets/icons/) | `favicon.ico`, `favicon.svg` (troca de cor no modo escuro), apple-touch-icon, ícones PWA e `site.webmanifest` |
| [`og/`](static/assets/og/) | Imagem de compartilhamento 1200×630 (Open Graph / Twitter) |

## Stack

| Camada | Tecnologia |
| --- | --- |
| Linguagem | Python 3.12+ |
| Framework | Django 5.x (views, forms, templates, autenticação e messages nativos) |
| Banco de dados | PostgreSQL 17, rodando em Docker Compose, com o driver `psycopg` 3 |
| Frontend | Templates do Django + CSS puro, sem framework e sem JavaScript obrigatório |

## Como rodar

Pré-requisitos: Python 3.12 ou 3.13 e Docker.

```bash
# Banco de dados
cp .env.example .env
docker compose up -d

# Ambiente Python
python -m venv .venv
source .venv/Scripts/activate        # Windows (Git Bash); no Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

# Tabelas, categorias iniciais e primeiro atendente
python manage.py migrate
python manage.py loaddata categories
python manage.py createsuperuser

# Servidor
python manage.py runserver
```

Acesse <http://127.0.0.1:8000/> (landing page), clique em **Entrar** com o atendente criado e cadastre os demais usuários em **Usuários**.

## Documentação

| Documento | Conteúdo |
| --- | --- |
| [specs/overview.md](specs/overview.md) | Visão geral, escopo, perfis e roteiro de construção |
| [specs/contracts.md](specs/contracts.md) | Backend: configuração, banco, models, regras de negócio, forms e rotas |
| [specs/interfaces.md](specs/interfaces.md) | Páginas, templates, layout, cores e uso da marca |
| [specs/tasks.md](specs/tasks.md) | Checklist de desenvolvimento, fase a fase |
| [AGENTS.md](AGENTS.md) | Convenções para quem for mexer no código |
