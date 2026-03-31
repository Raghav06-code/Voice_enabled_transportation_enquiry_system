import requests
try:
    resp = requests.post("http://127.0.0.1:5001/api/query", json={"text": "show me all the routes", "lang": "en", "user_id": 1})
    print(resp.status_code)
    print(resp.text)
except Exception as e:
    print(e)
