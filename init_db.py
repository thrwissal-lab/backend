import sqlite3
from pathlib import Path

DB = Path(__file__).parent / "essalam.db"
con = sqlite3.connect(DB)

con.executescript("""
CREATE TABLE IF NOT EXISTS utilisateurs (
  id INTEGER PRIMARY KEY,
  nom TEXT NOT NULL,
  telephone TEXT NOT NULL UNIQUE,
  mot_de_passe TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'patient'
    CHECK (role IN ('patient','infirmier','chef'))
);

CREATE TABLE IF NOT EXISTS services (
  id INTEGER PRIMARY KEY,
  nom_fr TEXT NOT NULL UNIQUE,
  nom_ar TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS rendez_vous (
  id INTEGER PRIMARY KEY,
  reference TEXT NOT NULL UNIQUE,
  patient_id INTEGER NOT NULL REFERENCES utilisateurs(id),
  service_id INTEGER NOT NULL REFERENCES services(id),
  infirmier_id INTEGER REFERENCES utilisateurs(id),
  date_rdv TEXT NOT NULL,
  heure_rdv TEXT NOT NULL,
  statut TEXT NOT NULL DEFAULT 'en_attente'
    CHECK (statut IN ('en_attente','confirme','en_cours','termine','absent')),
  UNIQUE (infirmier_id, date_rdv, heure_rdv)
);
""")

con.executemany(
    "INSERT OR IGNORE INTO services (nom_fr, nom_ar) VALUES (?, ?)",
    [("Consultation générale", "الفحص العام"),
     ("Soins infirmiers", "العلاجات التمريضية"),
     ("Vaccination", "التلقيح"),
     ("Suivi mère-enfant", "تتبع صحة الأم والطفل"),
     ("Suivi des maladies chroniques", "تتبع الأمراض المزمنة")])
con.commit()
con.close()
print("Database created")