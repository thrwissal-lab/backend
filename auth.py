import secrets, sqlite3
from pathlib import Path
from flask import Blueprint, jsonify, request
from itsdangerous import URLSafeTimedSerializer
from werkzeug.security import generate_password_hash, check_password_hash

auth = Blueprint("auth", __name__)
BASE = Path(__file__).parent
DB = BASE / "essalam.db"

KEY_FILE = BASE / "secret.key"
if not KEY_FILE.exists():
    KEY_FILE.write_text(secrets.token_hex(32))
signer = URLSafeTimedSerializer(KEY_FILE.read_text())

@auth.post("/api/register")
def register():
    data = request.get_json(silent=True) or {}
    nom = str(data.get("nom", "")).strip()
    tel = str(data.get("telephone", "")).strip()
    mdp = str(data.get("mot_de_passe", ""))
    if not nom or not tel or len(mdp) < 8:
        return jsonify(error="Nom, téléphone et mot de passe (8 caractères min.) requis"), 400
    con = sqlite3.connect(DB)
    try:
        with con:
            con.execute(
                "INSERT INTO utilisateurs (nom, telephone, mot_de_passe) VALUES (?, ?, ?)",
                (nom, tel, generate_password_hash(mdp)))
    except sqlite3.IntegrityError:
        return jsonify(error="Ce numéro est déjà utilisé"), 409
    finally:
        con.close()
    return jsonify(message="Compte créé"), 201

@auth.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    con = sqlite3.connect(DB)
    row = con.execute(
        "SELECT id, nom, mot_de_passe, role FROM utilisateurs WHERE telephone = ?",
        (str(data.get("telephone", "")).strip(),)).fetchone()
    con.close()
    if not row or not check_password_hash(row[2], str(data.get("mot_de_passe", ""))):
        return jsonify(error="Identifiants incorrects"), 401
    token = signer.dumps({"id": row[0], "role": row[3]})
    return jsonify(token=token, nom=row[1], role=row[3])