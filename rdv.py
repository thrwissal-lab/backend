import secrets, sqlite3
from datetime import datetime
from flask import Blueprint, jsonify, request
from itsdangerous import BadData
from auth import DB, signer

rdv = Blueprint("rdv", __name__)

def current_user():
    token = request.headers.get("Authorization", "").removeprefix("Bearer ")
    try:
        return signer.loads(token, max_age=86400)
    except BadData:
        return None

@rdv.post("/api/rendez-vous")
def book():
    user = current_user()
    if not user or user["role"] != "patient":
        return jsonify(error="Connexion requise"), 401
    data = request.get_json(silent=True) or {}
    try:
        quand = datetime.strptime(f"{data['date']} {data['heure']}", "%Y-%m-%d %H:%M")
        service = int(data["service_id"])
    except (KeyError, ValueError, TypeError):
        return jsonify(error="Données invalides"), 400
    if (quand <= datetime.now() or quand.weekday() > 4
            or not 8 <= quand.hour < 16 or quand.minute not in (0, 30)):
        return jsonify(error="Créneau non disponible"), 400
    date, heure = quand.strftime("%Y-%m-%d"), quand.strftime("%H:%M")
    ref = "RDV-" + secrets.token_hex(4).upper()
    con = sqlite3.connect(DB)
    try:
        with con:
            con.execute("BEGIN IMMEDIATE")
            if not con.execute("SELECT 1 FROM services WHERE id=?", (service,)).fetchone():
                return jsonify(error="Service inconnu"), 400
            if con.execute("SELECT 1 FROM rendez_vous WHERE service_id=? AND date_rdv=? AND heure_rdv=?",
                           (service, date, heure)).fetchone():
                return jsonify(error="Créneau déjà réservé"), 409
            con.execute("INSERT INTO rendez_vous (reference, patient_id, service_id, date_rdv, heure_rdv) VALUES (?,?,?,?,?)",
                        (ref, user["id"], service, date, heure))
    finally:
        con.close()
    return jsonify(reference=ref), 201

@rdv.get("/api/rendez-vous")
def my_appointments():
    user = current_user()
    if not user:
        return jsonify(error="Connexion requise"), 401
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    rows = con.execute("""SELECT r.reference, s.nom_fr, s.nom_ar, r.date_rdv, r.heure_rdv, r.statut
        FROM rendez_vous r JOIN services s ON s.id = r.service_id
        WHERE r.patient_id = ? ORDER BY r.date_rdv, r.heure_rdv""", (user["id"],)).fetchall()
    con.close()
    return jsonify([dict(r) for r in rows])