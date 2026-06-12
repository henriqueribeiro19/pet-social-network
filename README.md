# 🐾 Pet Social Network

Plataforma web para adoção e apadrinhamento de pets, com arquitetura híbrida utilizando **MySQL**, **MongoDB** e **Redis**.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green)
![MySQL](https://img.shields.io/badge/MySQL-8.0-orange)
![MongoDB](https://img.shields.io/badge/MongoDB-7.0-green)
![Redis](https://img.shields.io/badge/Redis-7.2-red)

---

## 📋 Sobre o Projeto

Sistema completo de rede social para adoção de pets, conectando pessoas a animais que precisam de um lar. Implementa arquitetura híbrida com 3 bancos de dados especializados, seguindo boas práticas de modelagem (Embedding + Referencing) e cache inteligente.

### ✨ Funcionalidades

- 🐕 Cadastro de pets (múltiplas espécies)
- 💰 Sistema de doações
- 🏠 Solicitações de adoção
- 📊 Dashboard administrativo
- 🚀 API REST documentada
- ⚡ Cache inteligente com Redis

---

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────┐
│      FASTAPI - API GATEWAY              │
│     (Python Assíncrono)                 │
└────────┬────────────┬────────────┬──────┘
         │            │            │
         ▼            ▼            ▼
    ┌────────┐  ┌─────────┐  ┌────────┐
    │ MySQL  │  │MongoDB  │  │ Redis  │
    │ :3307  │  │ :27017  │  │ :6379  │
    └────────┘  └─────────┘  └────────┘
```

| Banco | Responsabilidade |
|-------|-------------------|
| **MySQL** | Dados estruturados (pets, doações, adoções) |
| **MongoDB** | Documentos complexos (health_info, logs) |
| **Redis** | Cache e performance |

---

## 🚀 Tecnologias

- **Backend:** Python 3.10+, FastAPI, Uvicorn
- **Bancos de Dados:** MySQL 8.0, MongoDB 7.0, Redis 7.2
- **Frontend:** HTML5, TailwindCSS, JavaScript
- **Containerização:** Docker, Docker Compose

---

## 📦 Instalação

### Pré-requisitos

- Python 3.10+
- Docker Desktop
- Git

### Passos

1. **Clone o repositório**
```bash
git clone https://github.com/SEU_USUARIO/pet-social.git
cd pet-social
```

2. **Crie o ambiente virtual**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Instale as dependências**
```bash
pip install -r requirements.txt
```

4. **Configure as variáveis de ambiente**
```bash
# Copie o arquivo de exemplo
cp .env.example .env

# Edite com suas configurações
```

5. **Inicie os bancos de dados**
```bash
docker-compose up -d
```

6. **Execute a aplicação**
```bash
python app.py
```

7. **Acesse**
- Frontend: http://localhost:8000
- Admin: http://localhost:8000/admin
- API Docs: http://localhost:8000/docs

---

## 🧪 Testes

```bash
# Teste simples (2 registros)
python test_databases_simples.py

# Popular banco completo (25 pets)
python populate_database.py

# Visualizar dados
python view_data.py
```

---

## 📁 Estrutura do Projeto

```
pet-social/
├── app.py                      # Aplicação principal
├── services/
│   ├── mysql_service.py        # Serviço MySQL
│   ├── mongodb_service.py      # Serviço MongoDB
│   └── redis_service.py        # Serviço Redis
├── templates/                  # Templates HTML
├── docker-compose.yml          # Configuração Docker
├── requirements.txt            # Dependências Python
└── .env.example                # Exemplo de variáveis
```

---

## 📚 Documentação

- [Arquitetura Detalhada](ARQUITETURA.md)
- [Guia de Instalação](INSTALL.md)
- [Guia de Testes](TESTES.md)
- [Apresentação do Projeto](APRESENTACAO.md)

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues ou pull requests.

---

## 📝 Licença

Este projeto está sob a licença MIT.

---

## 👨‍💻 Autor

Desenvolvido por Henrique Ribeiro

---

**🐾 Pet Social Network - Conectando corações a patinhas! 💚**