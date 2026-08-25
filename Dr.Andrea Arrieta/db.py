import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "clinica.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS pacientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL DEFAULT '',
            fecha_nacimiento TEXT,
            sexo TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS profesionales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL DEFAULT '',
            especialidad TEXT,
            estado TEXT NOT NULL DEFAULT 'Activo'
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS tratamientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha_asignacion TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            fecha_inicio TEXT NOT NULL,
            fecha_fin TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS citas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            hora TEXT NOT NULL,
            paciente_id INTEGER NOT NULL,
            profesional_id INTEGER NOT NULL,
            FOREIGN KEY (paciente_id) REFERENCES pacientes (id),
            FOREIGN KEY (profesional_id) REFERENCES profesionales (id)
        )
    """)

    # Sembrar datos iniciales solo si las tablas están vacías,
    # para que el panel no se vea vacío la primera vez.
    if cur.execute("SELECT COUNT(*) FROM pacientes").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO pacientes (nombre, apellido, fecha_nacimiento, sexo) VALUES (?, ?, ?, ?)",
            [
                ("María", "López", "1990-04-12", "femenino"),
                ("Carlos", "Jiménez", "1985-09-03", "masculino"),
                ("Sofía", "Álvarez", "1998-01-27", "femenino"),
                ("Carlos", "Mendoza", "1993-06-15", "masculino"),
                ("Valeria", "Ríos", "1996-11-02", "femenino"),
            ],
        )

    if cur.execute("SELECT COUNT(*) FROM profesionales").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO profesionales (nombre, apellido, especialidad, estado) VALUES (?, ?, ?, ?)",
            [
                ("Dra. Andrea", "Arrieta", "Psicología Clínica", "Activo"),
                ("Dr. Martín", "Torres", "Terapia Familiar", "Activo"),
                ("Laura", "Martínez", "Psicología Clínica", "Activo"),
                ("Carlos", "Ruiz Ramírez", "Terapia Familiar", "Activo"),
                ("Valentina", "Gómez", "Psiquiatría", "Inactivo"),
                ("Andrés", "García López", "Psicología Infantil", "Activo"),
            ],
        )

    if cur.execute("SELECT COUNT(*) FROM tratamientos").fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO tratamientos (fecha_asignacion, descripcion, fecha_inicio, fecha_fin) VALUES (?, ?, ?, ?)",
            [
                ("2026-10-15", "Terapia Cognitivo Conductual - Fobia Social", "2026-10-20", None),
                ("2026-11-02", "Evaluación Neuropsicológica Inicial", "2026-11-05", "2026-08-25"),
                ("2026-10-18", "Intervención Familiar - Resolución de Conflictos", "2026-11-22", None),
            ],
        )

    if cur.execute("SELECT COUNT(*) FROM citas").fetchone()[0] == 0:
        pacientes = {r["nombre"]: r["id"] for r in cur.execute("SELECT id, nombre FROM pacientes")}
        profesionales = {r["nombre"]: r["id"] for r in cur.execute("SELECT id, nombre FROM profesionales")}
        cur.executemany(
            "INSERT INTO citas (fecha, hora, paciente_id, profesional_id) VALUES (?, ?, ?, ?)",
            [
                ("2026-10-12", "09:00", pacientes["María"], profesionales["Dra. Andrea"]),
                ("2026-10-12", "11:30", pacientes["Carlos"], profesionales["Dra. Andrea"]),
                ("2026-10-13", "14:00", pacientes["Sofía"], profesionales["Dr. Martín"]),
            ],
        )

    conn.commit()
    conn.close()


# ---------- Pacientes ----------

def listar_pacientes():
    conn = get_conn()
    filas = conn.execute(
        "SELECT id, nombre, apellido, fecha_nacimiento, sexo FROM pacientes ORDER BY nombre, apellido"
    ).fetchall()
    conn.close()
    return filas


def crear_paciente(nombre, apellido, fecha_nacimiento, sexo):
    conn = get_conn()
    conn.execute(
        "INSERT INTO pacientes (nombre, apellido, fecha_nacimiento, sexo) VALUES (?, ?, ?, ?)",
        (nombre, apellido, fecha_nacimiento or None, sexo or None),
    )
    conn.commit()
    conn.close()


# ---------- Profesionales ----------

def listar_profesionales():
    conn = get_conn()
    filas = conn.execute(
        "SELECT id, nombre, apellido, especialidad, estado FROM profesionales ORDER BY nombre, apellido"
    ).fetchall()
    conn.close()
    return filas


def crear_profesional(nombre, apellido, especialidad):
    conn = get_conn()
    conn.execute(
        "INSERT INTO profesionales (nombre, apellido, especialidad, estado) VALUES (?, ?, ?, 'Activo')",
        (nombre, apellido, especialidad or None),
    )
    conn.commit()
    conn.close()


# ---------- Tratamientos ----------

def listar_tratamientos():
    conn = get_conn()
    filas = conn.execute(
        "SELECT id, fecha_asignacion, descripcion, fecha_inicio, fecha_fin FROM tratamientos ORDER BY fecha_asignacion DESC"
    ).fetchall()
    conn.close()
    return filas


def crear_tratamiento(fecha_asignacion, descripcion, fecha_inicio, fecha_fin):
    conn = get_conn()
    conn.execute(
        "INSERT INTO tratamientos (fecha_asignacion, descripcion, fecha_inicio, fecha_fin) VALUES (?, ?, ?, ?)",
        (fecha_asignacion, descripcion, fecha_inicio, fecha_fin or None),
    )
    conn.commit()
    conn.close()


# ---------- Citas ----------

def listar_citas():
    conn = get_conn()
    filas = conn.execute("""
        SELECT citas.id, citas.fecha, citas.hora,
               (pacientes.nombre || ' ' || pacientes.apellido) AS paciente,
               (profesionales.nombre || ' ' || profesionales.apellido) AS profesional
        FROM citas
        JOIN pacientes ON pacientes.id = citas.paciente_id
        JOIN profesionales ON profesionales.id = citas.profesional_id
        ORDER BY citas.fecha, citas.hora
    """).fetchall()
    conn.close()
    return filas


def crear_cita(fecha, hora, paciente_id, profesional_id):
    conn = get_conn()
    conn.execute(
        "INSERT INTO citas (fecha, hora, paciente_id, profesional_id) VALUES (?, ?, ?, ?)",
        (fecha, hora, paciente_id, profesional_id),
    )
    conn.commit()
    conn.close()
