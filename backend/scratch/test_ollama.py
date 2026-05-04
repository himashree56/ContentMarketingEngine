import httpx
import json

def test_ollama():
    url = "http://localhost:11434/api/generate"
    data = {
        "model": "mistral",
        "prompt": "hello",
        "stream": False
    }
    
    try:
        response = httpx.post(url, json=data, timeout=30.0)
        print(f"Status Code: {response.status_code}")
        print(f"Response Body: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_ollama()
