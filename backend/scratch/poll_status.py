import httpx
import time
import sys

def poll_status(task_id):
    url = f"http://localhost:8001/status/{task_id}"
    print(f"Polling status for task: {task_id}")
    
    start_time = time.time()
    timeout = 120 # 2 minutes max
    
    while time.time() - start_time < timeout:
        try:
            response = httpx.get(url, timeout=10.0)
            data = response.json()
            status = data.get("status")
            print(f"[{int(time.time() - start_time)}s] Status: {status}")
            
            if status == "done":
                print("\nSUCCESS! Result:")
                print(json.dumps(data.get("result"), indent=2))
                return
            elif status == "failed":
                print(f"\nFAILED: {data.get('error')}")
                return
            
        except Exception as e:
            print(f"Polling error: {e}")
        
        time.sleep(5)
    
    print("\nPolling timed out.")

if __name__ == "__main__":
    import json
    if len(sys.argv) > 1:
        poll_status(sys.argv[1])
    else:
        print("Usage: python poll_status.py <task_id>")
