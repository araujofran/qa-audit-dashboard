```markdown
# 🛡️ QA Audit Dashboard - SecOps & Banking Edition

![Python](https://img.shields.io/badge/Python-3.14+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red.svg)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0+-green.svg)
![Security](https://img.shields.io/badge/AppSec-OWASP_Compliant-brightgreen.svg)

## 📖 Sobre o Projeto

Este projeto consiste em uma aplicação analítica de auditoria de qualidade (QA) desenvolvida sob rigorosas restrições de **Segurança da Informação (AppSec)** para ambientes bancários. O sistema atua como um pipeline de dados ponta a ponta: ingere relatórios não-estruturados (arquivos `.txt`), realiza o *parsing* inteligente via Regex, estrutura os dados em memória (JSON/Pandas) e renderiza *dashboards* interativos, tudo garantido por uma barreira de autenticação *Server-Side*.

A arquitetura foi desenhada para o princípio de **Secure by Design**, mitigando riscos de exposição no *Client-Side* e garantindo conformidade com políticas de Controle de Acesso Baseado em Papéis (RBAC).

## 🏗️ Arquitetura e Tech Stack

* **Frontend & UI/UX:** Streamlit (Renderização Server-Side) e Plotly
* **Processamento de Dados:** Pandas (Data Flattening) e Regex
* **ORM e Banco de Dados:** SQLAlchemy (Suporte Multi-Dialeto: SQLite local e SQL Server via `pyodbc`)
* **Criptografia e Hashing:** Werkzeug Security (PBKDF2: SHA-256)
* **Testes Automatizados:** Pytest (Foco em Unit Tests de Criptografia)
* **Exportação:** `xlsxwriter` (Geração de arquivos Excel formatados)

## 🚀 Funcionalidades Principais

1. **Parser Multidimensional:** Algoritmo extrator que fatia relatórios textuais brutos do sistema em *Metadados*, *Linha do Tempo*, *Avaliações Qualitativas* e *Notas Quantitativas*.
2. **Motor de Exportação Consolidada:** Achatamento (*flattening*) de objetos JSON aninhados em matrizes bidimensionais para exportação massiva em `.xlsx`.
3. **Data Visualization:** Agregação de dados em tempo real para geração de métricas de desempenho (Média de Notas, Ranking de Atendentes).
4. **Gateway de Segurança Intransponível:** Bloqueio de roteamento (`st.stop()`) que impede o envio de código ao navegador antes da validação de token de sessão.
5. **RBAC e Painel Admin:** - Visão restrita para *Analistas* (apenas visualização e upload de relatórios).
   - Visão estendida para *Administradores* (Gestão de usuários, CRUD e Auditoria de logs de acesso).

## 🔒 Segurança e Compliance (AppSec)

A aplicação foi auditada para operar em redes corporativas com as seguintes garantias:
* **Zero Plain-Text Passwords:** Senhas criptografadas com *salts* dinâmicos.
* **Idempotência de Banco:** Proteção contra inserções duplicadas no banco de dados.
* **Auditoria Contínua (Access Logs):** Registro persistente de endereços IP, *Timestamps* e status de todas as tentativas de acesso.
* **Prevenção de SQL Injection:** Utilização estrita de ORM (SQLAlchemy).

## ⚙️ Como Executar o Projeto (Ambiente Local)

### 1. Pré-requisitos
Certifique-se de ter o Python 3.10+ instalado e crie um ambiente virtual (`venv`).

```bash
# Criar e ativar o ambiente virtual (Windows)
python -m venv venv
venv\Scripts\activate

# Instalar as dependências
pip install -r requirements.txt

```

### 2. Inicialização do Banco de Dados Seguros

Antes de iniciar a aplicação, compile a estrutura do banco e gere a credencial inicial.

```bash
python db.py

```

### 3. Validação do SDLC (Testes Automatizados)

Para comprovar a integridade dos módulos de segurança, execute a suíte de testes:

```bash
pytest test_seguranca.py -v

```

### 4. Inicializar o Servidor Web

```bash
streamlit run app.py

```

Acesse `http://localhost:8501` no seu navegador.

## 📂 Estrutura do Diretório

```text
├── app.py                   # Core da aplicação (Frontend, Regras de Negócio e Parser)
├── db.py                    # Camada de Persistência (ORM), Modelagem e Hashing
├── test_seguranca.py        # Suíte de Testes Unitários (AppSec)
├── requirements.txt         # Mapeamento estrito de dependências
└── README.md                # Documentação técnica

```

