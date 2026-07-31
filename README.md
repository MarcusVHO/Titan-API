# 🚛 Titan API | Strategic Logistics & Warehouse Material Auditing Engine

![Python](https://img.shields.io/badge/Python-3.14%2B-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.124%2B-009688?logo=fastapi&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0%2B-red?logo=sqlalchemy&logoColor=white)
![Database](https://img.shields.io/badge/Database-PostgreSQL%20%7C%20MySQL-blue?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?logo=docker&logoColor=white)
![JWT Auth](https://img.shields.io/badge/Security-JWT%20%7C%20RBAC-green?logo=jsonwebtokens&logoColor=white)

> **API REST industrial de alta performance desenvolvida para automação, validação e auditoria em tempo real do fluxo de conferência de materiais e ordens de produção SAP em operações logísticas de grande porte (ex: DHL Supply Chain).**

---

## 🎯 Sobre o Projeto & Contexto de Negócio

O **Titan API** é o núcleo backend da plataforma **Titan**, concebido para resolver desafios reais de auditoria, conferência física de carga e rastreabilidade logística enfrentados em operações industriais de alto volume.

Em ambientes operacionais de grande escala (como a gestão de **tabaco e materiais industriais na DHL**), conferências manuais de Ordens de Produção SAP frequentemente acarretam divergências de estoque, lentidão no faturamento e gargalos operacionais.

### 💡 Solução Engenheirada
O **Titan API** automatiza a ingestão de ordens de produção em PDF, executa parsing estruturado de dados SAP, valida a integridade de pesos e movimentações de carga em tempo real, gerencia permissões granulares de acesso (RBAC) e oferece total auditabilidade das etapas de conferência realizadas pelos operadores.

---

## 🛠️ Tech Stack & Decisões Tecnológicas

| Categoria | Tecnologia | Justificativa Técnica |
| :--- | :--- | :--- |
| **Linguagem** | `Python 3.14+` | Alta performance, tipagem moderna e suporte assíncrono nativo. |
| **Framework Web** | `FastAPI` | Desempenho assíncrono elevado (`uvicorn`/`starlette`), validação estrita com Pydantic v2 e documentação OpenAPI nativa. |
| **ORM & Persistência** | `SQLAlchemy 2.0` | Mapeamento relacional robusto, gestão eficiente de transações (`session.flush`/`commit`/`rollback`) e suporte a PostgreSQL/MySQL. |
| **Parsing de PDF / SAP** | `pdfplumber` + `re` | Mecanismo customizado para extração de dados tabulares e padrões de Ordens de Produção SAP via expressões regulares. |
| **Segurança & Auth** | `JWT` + `Passlib` + `Argon2` / `Bcrypt` | Autenticação stateless segura via Bearer Tokens e encriptação forte de senhas. |
| **Containerização** | `Docker` & `Docker Compose` | Ambientes reprodutíveis, isolamento de microsserviços e pronto para deploy em produção/VPS. |
| **Observabilidade** | `Sentry SDK` | Monitoramento contínuo, captura de exceções em tempo real e rastreabilidade de erros. |

---

## 🏗️ Arquitetura & Padrões de Projeto

O projeto adota uma **Arquitetura Modular Orientada a Domínios (Feature-Based Architecture)** combinada com o **Repository Pattern** e **Separação em Camadas**.

```text
app/
├── config/                  # Configurações centralizadas e leitura de variáveis de ambiente (.env)
├── core/                    # Módulos transversais (JWT, Custom Exception Handlers, Standard Responses)
├── database/                # Conexão ORM (SQLAlchemy Engine, gerencimento de sessões)
├── infra/                   # Serviços de infraestrutura externa (ex: OrderPdfExtractor)
└── domains/                 # Domínios de negócio isolados
    ├── auth/                # Autenticação, geração e validação de Tokens JWT
    ├── users/               # Gestão de usuários, papéis e permissões (RBAC)
    ├── mhe_machines/        # Cadastro e acompanhamento de máquinas operacionais (MHE)
    ├── tobacco/             # Gestão de Ordens de Produção SAP e lotes de tabaco
    ├── tobacco_conference/  # Workflow em tempo real da conferência física de materiais
    └── tobacco_weight/      # Módulo de aferição, tolerância e auditoria de pesos
```

### 🧠 Destaques de Engenharia & Clean Code
- **Repository Pattern**: Separação clara entre as regras de negócio e a camada de acesso a dados, facilitando testabilidade e substituição do motor de persistência.
- **SAP PDF Extraction Engine**: Módulo `OrderPdfExtractor` capaz de analisar documentos complexos de Ordens SAP, extraindo números de ordem, códigos de material, descrições, quantidades em KG e depósitos (`Storage Location`).
- **Tratamento de Exceções Padronizado**: Middleware e exception handlers customizados interceptam falhas HTTP e erros inesperados, garantindo respostas em formato JSON unificado (`ApiResponse`) sem vazar dados sensíveis da infraestrutura.
- **RBAC & Route Guards**: Validação rigorosa de tokens e escopos via dependências do FastAPI (`Depends(token_verifier)` e `check_role`), restringindo ações críticas (alteração de status, deleção, relatórios) a perfis autorizados (`admin`, `checker`).

---

## 🔌 Principais Endpoints da API

A documentação interativa completa é gerada automaticamente pelo FastAPI:
- 📖 **Swagger UI**: `http://localhost:25566/docs`
- 📘 **ReDoc**: `http://localhost:25566/redoc`

### 🔑 Autenticação & Usuários
| Método | Endpoint | Descrição | Permissão |
| :--- | :--- | :--- | :--- |
| `POST` | `/auth/login` | Autenticação de usuário e emissão de JWT Token | Público |
| `GET` | `/user/` | Listagem de usuários cadastrados no sistema | Autenticado |
| `POST` | `/user/` | Cadastro de novos usuários com nível de acesso | Admin |

### 📦 Tabaco & Ordens de Produção (SAP Integration)
| Método | Endpoint | Descrição | Permissão |
| :--- | :--- | :--- | :--- |
| `POST` | `/tobacco/insert_items` | Parsing e ingestão automática de PDFs de Ordens SAP | Admin / Checker |
| `GET` | `/tobacco/get_orders` | Consulta de ordens ativas com filtros dinâmicos | Autenticado |
| `PUT` | `/tobacco/update_order` | Atualização de itens da ordem via re-upload de PDF SAP | Admin / Checker |
| `POST` | `/tobacco/update_status` | Alteração auditada do status da ordem de produção | Admin |
| `GET` | `/tobacco/get_report` | Geração de relatório consolidado da ordem | Admin |

### ⚖️ Conferência & Pesagem de Materiais
| Método | Endpoint | Descrição | Permissão |
| :--- | :--- | :--- | :--- |
| `POST` | `/tobacco_conference/` | Registrar conferência física de caixa/lote | Autenticado |
| `POST` | `/tobacco_weight/` | Inserção e registro de aferição de peso do lote | Admin / Checker |
| `GET` | `/tobacco_weight/` | Listagem e auditoria de pesos de materiais | Admin / Checker |
| `DELETE` | `/tobacco_weight/` | Remoção de registro de peso | Admin / Checker |

---

## ⚙️ Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto configurando as credenciais do ambiente:

```env
# Configurações de Autenticação JWT
JWT_SECRET=seu_segredo_jwt_super_seguro
JWT_ALGORITHM=HS256
JWT_EXPIRE_HOURS=8

# Limites Operacionais
LAST_MOVEMENT_LIMIT=20

# Conexão com Banco de Dados
DB_HOST=localhost
DB_PORT=3306
DB_USER=seu_usuario
DB_PASSWORD=sua_senha
DB_SCHEMA=titan_database
```

---

## 🐳 Execução com Docker (Recomendado)

O projeto conta com suporte nativo a **Docker** e **Docker Compose**, simplificando a inicialização do ambiente de desenvolvimento ou produção.

### Subindo os contêineres:
```bash
# Clone o repositório
git clone https://github.com/MarcusVHO/Titan-API.git
cd Titan-API

# Inicie o ambiente com Docker Compose
docker compose up --build -d
```

A API estará acessível no endereço: `http://localhost:25566`

---

## 💻 Execução Local (Sem Docker)

### Pré-requisitos
- Python 3.14+
- Instância do PostgreSQL ou MySQL em execução

### Passo a Passo:

1. **Criar e ativar o ambiente virtual:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux / macOS
   # Windows: venv\Scripts\activate
   ```

2. **Instalar dependências:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Executar a aplicação:**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 25566 --reload
   ```

---

## 📈 Roadmap & Melhorias Futuras

- [x] Arquitetura modular por domínios (Feature-Based Architecture)
- [x] Autenticação JWT Stateless & Controle de Acesso por Função (RBAC)
- [x] Motor de parsing e ingestão de PDFs de Ordens SAP
- [x] Tratamento global de exceções e respostas padronizadas
- [x] Containerização completa com Docker & Docker Compose
- [ ] Cobertura de testes automatizados (Pytest / FastAPI TestClient)
- [ ] Pipeline de CI/CD automatizado via GitHub Actions
- [ ] Camada de cache com Redis para consultas frequentes de estoque

---

## 👨‍💻 Autor

**Marcus Vinicius Hilario de Oliveira**  
*Software Engineer | Backend & Logistics Automation Specialist*

- 🐙 **GitHub:** [MarcusVHO](https://github.com/MarcusVHO)
- 💼 **LinkedIn:** [Marcus Vinicius Hilario](https://linkedin.com/in/marcus-vinicius-hilario)
