
import requests
import json

def test():
    url = "http://127.0.0.1:8000/api/simulate"
    payload = {
        "query": "AAPL",
        "strike_pct": 105.0
    }
    headers = {
        "Content-Type": "application/json"
    }
    
    print(f"Sending request to {url} with query 'AAPL'...")
    try:
        response = requests.post(url, data=json.dumps(payload), headers=headers)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Success!")
            # print(response.json())
        else:
            print(f"Failure: {response.text}")
    except Exception as e:
        print(f"Connection Error: {e}")

if __name__ == "__main__":
    test()
