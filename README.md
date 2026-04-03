# Claudechatbot — Production-Ready FastAPI Chatbot

A professional FastAPI chatbot with Ollama (local LLM) + PostgreSQL, featuring logging, middleware, health checks, and connection pooling.

## ✅ Features

- 🤖 **Local AI** via Ollama (qwen2.5:3b)
- 🗄️ **PostgreSQL** with connection pooling
- 📋 **Centralised logging** (console + rotating file in production)
- 🔍 **Request logging middleware** (every request timed and logged)
- 💚 **Health endpoint** (`/health`) — checks DB + Ollama live
- 🔒 **JWT Auth ready** (Phase 2)
- ⚡ **Rate limiting ready** (Phase 3)
- 📖 **Swagger UI** at `/docs`

## 📁 Project Structure

```
claudechatbot/
├── main.py              # FastAPI app + all endpoints
├── config.py            # Centralised config (env vars)
├── database.py          # SQLAlchemy + connection pooling
├── models.py            # ORM models (User, Session, Message)
├── schemas.py           # Pydantic schemas
├── chat.py              # Ollama integration
├── logger.py            # Logging setup
├── middleware.py        # Request logging middleware
├── requirements.txt     # Dependencies
├── .env.example         # Environment variable template
└── .gitignore           # Protects .env from commits
```

## 🚀 Setup & Run

### Prerequisites
- Python 3.10+
- PostgreSQL 16
- Ollama (https://ollama.ai)

### 1. Clone & setup environment
```bash
git clone https://github.com/ShezzTRANS/chatbot_project.git
cd chatbot_project
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
```

### 2. Configure environment
```bash
copy .env.example .env
# Edit .env with your credentials
```

### 3. Setup PostgreSQL
```sql
CREATE DATABASE chatbot_db;
CREATE USER chatbot_user WITH PASSWORD 'chatbot_pass';
GRANT ALL PRIVILEGES ON DATABASE chatbot_db TO chatbot_user;
GRANT ALL ON SCHEMA public TO chatbot_user;
```

### 4. Start Ollama & pull model
```bash
ollama serve
ollama pull qwen2.5:3b
```

### 5. Run the app
```bash
uvicorn main:app --reload
```

## 🌐 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Live status of API, DB & Ollama |
| GET | `/docs` | Swagger interactive UI |
| POST | `/users` | Create a new user |
| POST | `/chat` | Send message, get AI response |

## 🔒 Security

- All credentials managed via `.env` file
- `.env` excluded from Git via `.gitignore`
- JWT auth ready for Phase 2
- Rate limiting ready for Phase 3

## 📜 License
MIT
