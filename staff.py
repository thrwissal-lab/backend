import sqlite3
from flask import Blueprint, jsonify, request
from auth import DB
from rdv import current_user

staff = Blueprint("staff", __name__)

def query(sql, args=()):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    try:
        with con:
            cur = con.execute(sql, args)
            return [dict(r) for r in cur.fetchall()], cur.rowcount
    finally:
        con.close()

def is_role(role):
    user = current_user()
    return user if user and user["role"] == role else None

LIST = """SELECT r.id, p.nom AS patient, s.nom_fr, s.nom_ar, r.date_rdv,
  r.heure_rdv, r.statut, r.infirmier_id, i.nom AS infirmier
  FROM rendez_vous r
  JOIN utilisateurs p ON p.id = r.patient_id
  JOIN services s ON s.id = r.service_id
  LEFT JOIN utilisateurs i ON i.id = r.infirmier_id """
ORDER = " ORDER BY r.date_rdv, r.heure_rdv"

@staff.get("/api/chef/rendez-vous")
def all_appointments():
    if not is_role("chef"):
        return jsonify(error="Accès refusé"), 403
    return jsonify(query(LIST + ORDER)[0])

@staff.get("/api/chef/infirmiers")
def nurses():
    if not is_role("chef"):
        return jsonify(error="Accès refusé"), 403
    return jsonify(query("SELECT id, nom FROM utilisateurs WHERE role='infirmier'")[0])

@staff.patch("/api/chef/rendez-vous/<int:rid>")
def assign(rid):
    if not is_role("chef"):
        return jsonify(error="Accès refusé"), 403
    nurse = (request.get_json(silent=True) or {}).get("infirmier_id")
    if not query("SELECT 1 FROM utilisateurs WHERE id=? AND role='infirmier'", (nurse,))[0]:
        return jsonify(error="Infirmier inconnu"), 400
    try:
        count = query("UPDATE rendez_vous SET infirmier_id=?, statut='confirme' WHERE id=?",
                      (nurse, rid))[1]
    except sqlite3.IntegrityError:
        return jsonify(error="Cet infirmier est déjà occupé"), 409
    return (jsonify(message="Attribué"), 200) if count else (jsonify(error="Introuvable"), 404)

@staff.get("/api/infirmier/rendez-vous")
def agenda():
    user = is_role("infirmier")
    if not user:
        return jsonify(error="Accès refusé"), 403
    return jsonify(query(LIST + "WHERE r.infirmier_id=?" + ORDER, (user["id"],))[0])

@staff.patch("/api/infirmier/rendez-vous/<int:rid>")
def update_status(rid):
    user = is_role("infirmier")
    if not user:
        return jsonify(error="Accès refusé"), 403
    statut = (request.get_json(silent=True) or {}).get("statut")
    if statut not in ("en_cours", "termine", "absent"):
        return jsonify(error="Statut invalide"), 400
    count = query("UPDATE rendez_vous SET statut=? WHERE id=? AND infirmier_id=?",
                  (statut, rid, user["id"]))[1]
    return (jsonify(message="Mis à jour"), 200) if count else (jsonify(error="Introuvable"), 404)