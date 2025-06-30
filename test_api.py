import requests

try:
    response = requests.get("http://localhost:8000/ping")
    print("Status:", response.status_code)
    print("Data:", response.json())
except Exception as e:
    print("Erreur :", e)
