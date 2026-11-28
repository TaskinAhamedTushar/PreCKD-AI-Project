
import sqlite3
from pathlib import Path


# =================================================
# DATABASE CONFIGURATION
# =================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_NAME = str(PROJECT_DIR / "patient_data.db")


PATIENT_COLUMNS = (
    "id",
    "name",
    "age",
    "gender",
    "weight",
    "egfr",
    "creatinine",
    "potassium",
    "phosphorus",
    "height",
    "bun",
    "albumin",
    "sodium",
    "calcium",
    "glucose",
    "uacr",
)


# =================================================
# DATABASE CONNECTION
# =================================================

def get_connection():
    return sqlite3.connect(
        DB_NAME,
        timeout=30
    )


# =================================================
# INITIALIZE DATABASE
# =================================================

def init_db():

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                age INTEGER,
                gender TEXT,
                weight REAL,
                egfr REAL,
                creatinine REAL,
                potassium REAL,
                phosphorus REAL
            )
        """)

        existing_columns = {
            row[1]
            for row in cursor.execute(
                "PRAGMA table_info(patients)"
            ).fetchall()
        }

        new_columns = {
            "height": "REAL",
            "bun": "REAL",
            "albumin": "REAL",
            "sodium": "REAL",
            "calcium": "REAL",
            "glucose": "REAL",
            "uacr": "REAL",
        }

        for column, data_type in new_columns.items():

            if column not in existing_columns:

                cursor.execute(
                    f"ALTER TABLE patients "
                    f"ADD COLUMN {column} {data_type}"
                )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# =================================================
# SAVE PATIENT
# =================================================

def save_patient(
    name,
    age,
    gender,
    weight,
    egfr,
    creatinine,
    potassium,
    phosphorus,
    height=None,
    bun=None,
    albumin=None,
    sodium=None,
    calcium=None,
    glucose=None,
    uacr=None,
):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO patients (
                name,
                age,
                gender,
                weight,
                egfr,
                creatinine,
                potassium,
                phosphorus,
                height,
                bun,
                albumin,
                sodium,
                calcium,
                glucose,
                uacr
            )
            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?, ?
            )
        """, (
            name,
            age,
            gender,
            weight,
            egfr,
            creatinine,
            potassium,
            phosphorus,
            height,
            bun,
            albumin,
            sodium,
            calcium,
            glucose,
            uacr,
        ))

        conn.commit()

        return cursor.lastrowid

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# =================================================
# GET ALL PATIENTS
# =================================================

def get_patients():

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                id,
                name,
                age,
                gender,
                weight,
                egfr,
                creatinine,
                potassium,
                phosphorus,
                height,
                bun,
                albumin,
                sodium,
                calcium,
                glucose,
                uacr
            FROM patients
            ORDER BY id DESC
        """)

        return cursor.fetchall()

    finally:
        conn.close()


# =================================================
# GET PATIENT BY ID
# =================================================

def get_patient_by_id(patient_id):

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                id,
                name,
                age,
                gender,
                weight,
                egfr,
                creatinine,
                potassium,
                phosphorus,
                height,
                bun,
                albumin,
                sodium,
                calcium,
                glucose,
                uacr
            FROM patients
            WHERE id = ?
        """, (patient_id,))

        return cursor.fetchone()

    finally:
        conn.close()


# =================================================
# GET PATIENT COUNT
# =================================================

def get_patient_count():

    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM patients
        """)

        result = cursor.fetchone()

        return result[0] if result else 0

    finally:
        conn.close()
