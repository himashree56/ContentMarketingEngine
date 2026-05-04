# Content Generation Flow

This document describes the lifecycle of a request in the Marketing Engine.

## 🔄 The Pipeline
1. **Request Intake**:
   - User sends a POST request to `/generate` with a campaign brief.
   - FastAPI validates the brief (max 2000 chars).
   - A Celery task is dispatched, and a `task_id` is returned immediately.

2. **Async Execution**:
   - The **Celery Worker** picks up the task.
   - **Parallel Generation**:
     - Task A: LLM (Ollama/OpenRouter) generates Blog Post, Tweets, and SEO Tags.
     - Task B: Image Engine (Pollinations.ai) generates the visual asset.
   
3. **Data Recovery & Validation**:
   - The worker uses regex to "Smart Extract" JSON if the LLM includes conversational filler.
   - Pydantic validates the final structure.

4. **Polling**:
   - The user polls `/status/{task_id}`.
   - Once the worker finishes, the result is moved from "processing" to "done".
   - The final JSON (text + image_url) is delivered to the user.

## 🛠 Error Handling
- **LLM Fails**: Retries 3 times with exponential backoff.
- **Image Fails**: The system sets `image_url: null` and proceeds so the user still gets their text content.
- **JSON Corrupt**: The system attempts to clean the string before giving up.
