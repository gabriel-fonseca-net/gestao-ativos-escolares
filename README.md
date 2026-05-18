# Sistema de Gestão de Ativos Escolares

> Projeto Integrador - Eixo de Computação - UNIVESP - 2026/S1
> **Grupo 17**

Sistema web simplificado para apoiar a gestão patrimonial e tecnológica de ativos escolares (notebooks, lousas digitais, projetores, tablets, equipamentos de rede) no município de Cotia - SP. Desenvolvido como estudo de caso para a Secretaria Municipal de Educação.

## Funcionalidades

- **Login** com email e senha (hash scrypt)
- **Cadastro** de Ativos, Escolas e Categorias (CRUD completo)
- **Filtros e busca** por patrimônio, descrição, escola e situação
- **Movimentação** de ativos com histórico cronológico preservado
- **Manutenção:** abertura e fechamento de chamados, com atualização automática da situação do ativo
- **Relatórios:**
  - Conferência Patrimonial (tabela cruzada escolas × categorias)
  - Manutenções em Aberto (ordenadas por antiguidade, com destaque para chamados antigos)

## Stack técnica

| Camada | Tecnologia |
|---|---|
| Linguagem | Python 3.12 |
| Framework web | Flask |
| Banco de dados | SQLite |
| ORM | SQLAlchemy |
| Templates | Jinja2 |
| Autenticação | Flask-Login |
| Formulários | Flask-WTF (com proteção CSRF) |
| Gerenciador de pacotes | uv |

## Como rodar localmente

### Pré-requisitos

- Linux, macOS ou WSL no Windows
- Git instalado

### Passo a passo

\`\`\`bash
# 1. Clone o repositório
git clone https://github.com/gabriel-fonseca-net/gestao-ativos-escolares.git
cd gestao-ativos-escolares

# 2. Instale o uv (gerenciador de pacotes Python)
curl -LsSf https://astral.sh/uv/install.sh | sh
# (reabra o terminal depois de instalar)

# 3. Instale as dependências
uv sync

# 4. Crie o banco e popule com dados de exemplo
uv run python seed.py

# 5. Inicie o servidor
uv run python main.py
\`\`\`

Abra no navegador: **http://127.0.0.1:5000**

### Credenciais de teste

| Email | Senha |
|---|---|
| `admin@cotia.sp.gov.br` | `admin123` |

## Estrutura do projeto

\`\`\`
gestao-ativos-escolares/
├── app/
│   ├── __init__.py        # Configuração do Flask
│   ├── models.py          # Modelos do banco (6 tabelas)
│   ├── routes.py          # Rotas e lógica de negócio
│   ├── forms.py           # Formulários com validação
│   ├── templates/         # Páginas HTML (Jinja2)
│   └── static/            # CSS
├── instance/              # Banco SQLite (gerado automaticamente)
├── seed.py                # Popula o banco com dados iniciais
├── main.py                # Ponto de entrada da aplicação
└── pyproject.toml         # Dependências do projeto
\`\`\`

## Modelo de dados

O sistema é organizado em torno de 6 tabelas:

- **Escola** — unidades da rede municipal
- **Categoria** — tipos de equipamento
- **Usuario** — quem acessa o sistema
- **Ativo** — bem patrimonial (entidade central)
- **Movimentacao** — histórico de localização de cada ativo
- **Manutencao** — chamados técnicos com problema e solução

## Equipe

- Gabriel Oliveira Fonseca
- Gabriel Vitor
- Gabriel Vinicius Damo
- Rogerio Fornaza Barto
- George Winicius Alves Rocha

**Orientação pedagógica:** Prof. Gustavo Henrique Marques

## Licença

Projeto desenvolvido para fins estritamente acadêmicos no âmbito do Projeto Integrador da UNIVESP.