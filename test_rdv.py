from app import app

c = app.test_client()
user = {"telephone": "0600000000", "mot_de_passe": "test12345"}
token = c.post("/api/login", json=user).get_json()["token"]
h = {"Authorization": "Bearer " + token}
demande = {"service_id": 1, "date": "2027-01-12", "heure": "10:00"}
print(c.post("/api/rendez-vous", json=demande, headers=h).get_json())
print(c.get("/api/rendez-vous", headers=h).get_json())