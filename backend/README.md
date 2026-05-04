# AI Content Marketing Engine (Backend)

A high-performance, production-ready backend for generating multi-modal marketing content (blog posts, social media, and images) using a mix of Local AI (Ollama) and Cloud AI (OpenRouter).

## 🚀 Key Features
- **Dual-Provider Text Generation**: Seamlessly switch between local **Ollama** (TinyLlama/Mistral) and **OpenRouter** (Llama 3/Gemma) via `.env`.
- **Async Task Queue**: Uses **Celery + Redis** to handle long-running AI generations without blocking the API.
- **Image Generation**: Integrated with **Pollinations.ai** (Flux model) for high-quality marketing assets.
- **Graceful Degradation**: If image generation fails, the system still delivers the text content perfectly.
- **FastAPI Core**: Modern, type-safe Python API with automatic OpenAPI (Swagger) documentation.

## 🛠 Tech Stack
- **API**: FastAPI (Python 3.11+)
- **Task Worker**: Celery
- **Message Broker**: Redis
- **AI Inference**: Ollama (Local) / OpenRouter (Cloud)
- **Image Engine**: Pollinations.ai (Flux)

## ⚡ Quick Start
1. **Start Redis**: Run `redis-server.exe`.
2. **Start Worker**: `venv\Scripts\celery -A worker.celery_app worker --loglevel=info --pool=solo`
3. **Start API**: `venv\Scripts\uvicorn main:app --reload --port 8001`

---

*See [setup.md](./setup.md) for detailed installation instructions.*
