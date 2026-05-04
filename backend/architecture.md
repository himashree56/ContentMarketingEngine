# System Architecture

The AI Content Marketing Engine is built using a distributed micro-service pattern to ensure scalability and reliability.

## 🏗 Component Diagram

```mermaid
graph TD
    User((User)) --> API[FastAPI Server]
    API --> Broker[Redis Message Broker]
    Broker --> Worker[Celery Task Worker]
    
    subgraph "AI Engines"
        Worker --> LLM[Ollama / OpenRouter]
        Worker --> IMG[Pollinations.ai / Puter]
    end
    
    Worker --> Result[Redis Result Backend]
    API -.-> Result
```

## 🧩 Module Breakdown

### 1. Web Layer (`main.py`, `models.py`)
- Handles HTTP requests.
- Enforces strict data types for both input and output.
- Serves the `/status` endpoint for task tracking.

### 2. Task Layer (`tasks.py`, `worker.py`)
- Decouples AI generation from the request-response cycle.
- Orchestrates the concurrent calls to Text and Image services.

### 3. Service Layer (`services/`)
- **text_service.py**: Logic for switching between local/cloud providers and JSON parsing.
- **image_service.py**: Logic for prompt encoding and image generation.

### 4. Persistence Layer (Redis)
- Stores the message queue (tasks waiting to be done).
- Stores the results (JSON blobs indexed by `task_id`).
