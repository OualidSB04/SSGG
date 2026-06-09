# -*- coding: utf-8 -*-
"""
configurar.py — crea la base de datos del LMS, las tablas, datos de ejemplo
y un usuario administrador (admin / admin).

    python configurar.py
"""
import sqlite3
import random
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

DB = "lms.db"

SCHEMA = [
    """CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'admin',
        created_at TEXT NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS alumnos(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL, apellidos TEXT NOT NULL, email TEXT UNIQUE)""",
    """CREATE TABLE IF NOT EXISTS profesores(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL, apellidos TEXT NOT NULL, email TEXT UNIQUE)""",
    """CREATE TABLE IF NOT EXISTS cursos(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL, descripcion TEXT)""",
    """CREATE TABLE IF NOT EXISTS asignaturas(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL, descripcion TEXT)""",
    """CREATE TABLE IF NOT EXISTS matriculas(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        alumno_id INTEGER NOT NULL,
        curso_id INTEGER NOT NULL,
        fecha TEXT NOT NULL,
        FOREIGN KEY(alumno_id) REFERENCES alumnos(id) ON DELETE CASCADE,
        FOREIGN KEY(curso_id) REFERENCES cursos(id) ON DELETE CASCADE)""",
]

CURSOS = ["DAM 1º", "DAM 2º", "DAW 1º", "DAW 2º", "ASIR 1º", "ASIR 2º", "SMR 1º", "SMR 2º"]
ASIGNATURAS = [
    ("Programación", "Fundamentos de programación"),
    ("Bases de datos", "Modelado y SQL"),
    ("Lenguajes de marcas", "HTML/CSS/JS/XML"),
    ("Entornos de desarrollo", "Herramientas y metodologías"),
    ("Sistemas Informáticos", "SO y redes"),
    ("Acceso a datos", "DAO, ORM"),
    ("Desarrollo interfaces", "UI/UX en escritorio"),
    ("Seguridad", "Buenas prácticas y auditoría"),
]
NOMBRES = ["Lucía", "Martín", "Paula", "Hugo", "Sara", "Iván", "Noa", "Alberto",
           "Elena", "Carmen", "Diego", "Marta", "Pablo", "Alba", "Sergio", "Nuria"]
APELLIDOS = ["Díaz", "Cano", "Pérez", "Martín", "Cortés", "Marín", "López", "Ortega",
             "Gómez", "Cabrera", "Ruiz", "Romero", "Navarro", "Torres", "Vega", "Soto"]


def main():
    con = sqlite3.connect(DB)
    con.execute("PRAGMA foreign_keys = ON")
    for s in SCHEMA:
        con.execute(s)

    # Usuario admin
    cur = con.execute("SELECT COUNT(*) FROM users WHERE username='admin'")
    if cur.fetchone()[0] == 0:
        con.execute("INSERT INTO users(username,password_hash,role,created_at) VALUES(?,?,?,?)",
                    ("admin", generate_password_hash("admin"), "admin",
                     datetime.utcnow().isoformat()))
        print("✓ Usuario admin creado (admin / admin)")

    # Cursos
    if con.execute("SELECT COUNT(*) FROM cursos").fetchone()[0] == 0:
        for c in CURSOS:
            con.execute("INSERT INTO cursos(nombre,descripcion) VALUES(?,?)", (c, f"Grupo {c}"))
        for nombre, desc in ASIGNATURAS:
            con.execute("INSERT INTO asignaturas(nombre,descripcion) VALUES(?,?)", (nombre, desc))
        # Profesores
        for i in range(12):
            n = random.choice(NOMBRES); a = random.choice(APELLIDOS)
            con.execute("INSERT INTO profesores(nombre,apellidos,email) VALUES(?,?,?)",
                        (n, a, f"{n.lower()}.{a.lower()}.{i}@centro.edu"))
        # Alumnos
        alumno_ids = []
        for i in range(40):
            n = random.choice(NOMBRES); a = random.choice(APELLIDOS)
            con.execute("INSERT INTO alumnos(nombre,apellidos,email) VALUES(?,?,?)",
                        (n, a, f"{n.lower()}.{a.lower()}{i}@alumno.edu"))
            alumno_ids.append(con.execute("SELECT last_insert_rowid()").fetchone()[0])
        curso_ids = [r[0] for r in con.execute("SELECT id FROM cursos").fetchall()]
        # Matrículas repartidas en los últimos 12 meses
        for aid in alumno_ids:
            for cid in random.sample(curso_ids, random.randint(1, 3)):
                dias = random.randint(0, 360)
                fecha = (datetime.utcnow() - timedelta(days=dias)).date().isoformat()
                con.execute("INSERT INTO matriculas(alumno_id,curso_id,fecha) VALUES(?,?,?)",
                            (aid, cid, fecha))
        print("✓ Datos de ejemplo insertados")

    con.commit()
    con.close()
    print("✓ Base de datos lista:", DB)


if __name__ == "__main__":
    main()
