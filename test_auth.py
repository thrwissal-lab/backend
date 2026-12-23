from app import app

client = app.test_client()
user = {"nom": "Test Patient", "telephone": "0600000000", "mot_de_passe": "test12345"}
print(client.post("/api/register", json=user).get_json())
print(client.post("/api/login", json=user).get_json())