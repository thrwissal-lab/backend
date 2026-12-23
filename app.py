import sqlite3
from pathlib import Path
from flask import Flask, jsonify
from auth import auth
from rdv import rdv

app = Flask(__name__)
app.register_blueprint(auth)
app.register_blueprint(rdv)
DB = Path(__file__).parent / "essalam.db"

@app.get("/api/services")
def services():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    rows = con.execute("SELECT * FROM services ORDER BY id").fetchall()
    con.close()
    return jsonify([dict(r) for r in rows])

if __name__ == "__main__":
    app.run(debug=True)