# Setup and Installation Guide

Follow these steps to set up the environment on a Windows machine.

## 1. Prerequisites
- **Python 3.11+**
- **Node.js** (Optional, for Puter.js scripts)
- **Ollama** (For local inference)
- **Redis** (Windows version included in `/redis` folder)

## 2. Environment Configuration
Create a `.env` file in the `/backend` directory:

```env
# AI Provider (ollama or openrouter)
LLM_PROVIDER=openrouter
OPENROUTER_MODEL=openrouter/free
OPENROUTER_API_KEY=your_key_here

# Local Ollama Settings
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=tinyllama

# Infrastructure
REDIS_URL=redis://localhost:6379
```

## 3. Installation Steps
1. **Virtual Environment**:
   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Redis**:
   Navigate to the `/redis` folder and run:
   ```powershell
   .\redis-server.exe .\redis.windows.conf
   ```

3. **Ollama**:
   Download and install from [ollama.com](https://ollama.com). Pull your preferred model:
   ```powershell
   ollama pull tinyllama
   ```

## 4. Running the App
Open three separate terminals:

- **Terminal 1 (Redis)**: `.\redis-server.exe`
- **Terminal 2 (Celery)**: `venv\Scripts\celery -A worker.celery_app worker --loglevel=info --pool=solo`
- **Terminal 3 (FastAPI)**: `venv\Scripts\uvicorn main:app --reload --port 8001`
