import sqlite3
from werkzeug.security import generate_password_hash
from auth import DB

mdp = input("Mot de passe pour les comptes test (8 min.): ")
if len(mdp) < 8:
    raise SystemExit("Trop court")
con = sqlite3.connect(DB)
with con:
    for nom, tel, role in [("Chef Test", "0600000001", "chef"),
                           ("Infirmier Test", "0600000002", "infirmier")]:
        con.execute("INSERT OR IGNORE INTO utilisateurs (nom, telephone, mot_de_passe, role) VALUES (?,?,?,?)",
                    (nom, tel, generate_password_hash(mdp), role))
con.close()
print("Comptes créés")