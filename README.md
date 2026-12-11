# Clube Caravela

Plataforma digital para gestão de um clube infantil e familiar, conectando responsáveis, crianças e administradores em um ambiente integrado.

## Objetivo

Simplificar a gestão das atividades do clube, oferecendo ferramentas para:

- Cadastro de famílias e responsáveis.
- Inscrição e gerenciamento de crianças.
- Aprovação de inscrições e organização por categorias.
- Cadastro de encontros e controle de frequência.
- Gestão de mensalidades e pagamentos.
- Acompanhamento administrativo.

## Tecnologias

| Camada | Tecnologia |
|---|---|
| Backend | Python, Django e Django REST Framework |
| Banco de dados | PostgreSQL |
| Aplicativo mobile | Flutter e Dart |
| Painel administrativo | Django Templates e Django Admin |
| Infraestrutura | Docker e Docker Compose |
| Versionamento | Git e GitHub |

## Arquitetura

O projeto adota uma arquitetura de monólito modular, organizada em um monorepositório.

```text
clube-caravela/
├── backend/
├── mobile/
├── infrastructure/
├── docs/
├── .gitignore
└── README.md
```

O backend Django será responsável pelas regras de negócio e pela comunicação com o banco de dados. Os aplicativos Flutter consumirão a API disponibilizada pelo backend.

## Status

Em desenvolvimento — fase de preparação do ambiente e estruturação do projeto.

## Segurança e privacidade

O sistema será desenvolvido considerando a proteção dos dados pessoais de crianças e responsáveis, observando os princípios da Lei Geral de Proteção de Dados (LGPD).

Nenhum dado pessoal real, credencial ou segredo deve ser versionado neste repositório.

---

Desenvolvido como projeto de software para gestão de clubes infantis e familiares.