import httpx
import json

def test_generate():
    url = "http://localhost:8001/generate"
    data = {"brief": "A new line of high-performance, eco-friendly running shoes made from recycled ocean plastic."}
    
    try:
        response = httpx.post(url, json=data, timeout=10.0)
        print(f"Status Code: {response.status_code}")
        print(f"Response Body: {response.text}")
        
        if response.status_code == 202:
            task_id = response.json().get("task_id")
            print(f"TASK_ID: {task_id}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_generate()
