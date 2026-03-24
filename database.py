"""
database.py  —  MySQL version
──────────────────────────────
All DB interactions for the Face Attendance System.
Uses mysql-connector-python.
"""

import mysql.connector
from mysql.connector import Error
import numpy as np

# ── Connection config — edit these ───────────────────────────────────────────
DB_CONFIG = {
    "host":     "localhost",
    "port":     3306,
    "user":     "root",           # your MySQL username
    "password": "26102004",  # your MySQL password
    "database": "attendance_db",  # will be created automatically
}
# ─────────────────────────────────────────────────────────────────────────────


def get_connection():
    """Return a live MySQL connection."""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"[DB ERROR] Cannot connect to MySQL: {e}")
        raise


def _create_database_if_missing():
    """Create the database schema if it doesn't exist yet."""
    cfg = DB_CONFIG.copy()
    db_name = cfg.pop("database")          # connect without specifying DB first
    try:
        conn = mysql.connector.connect(**cfg)
        c = conn.cursor()
        c.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                  f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        conn.commit()
        c.close()
        conn.close()
    except Error as e:
        print(f"[DB ERROR] Could not create database: {e}")
        raise


def init_db():
    """Create tables if they don't exist."""
    _create_database_if_missing()
    conn = get_connection()
    c = conn.cursor()

    # Students — face encodings stored as LONGBLOB (128 float64 = 1024 bytes each)
    c.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id               INT           AUTO_INCREMENT PRIMARY KEY,
            name             VARCHAR(150)  NOT NULL,
            roll_no          VARCHAR(50)   NOT NULL UNIQUE,
            encoding_front   LONGBLOB,
            encoding_left    LONGBLOB,
            encoding_right   LONGBLOB,
            registered_at    TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)

    # Attendance — one row per student per day
    c.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id          INT          AUTO_INCREMENT PRIMARY KEY,
            student_id  INT          NOT NULL,
            date        DATE         NOT NULL,
            time        TIME         NOT NULL,
            status      VARCHAR(20)  DEFAULT 'Present',
            FOREIGN KEY (student_id) REFERENCES students(id)
                ON DELETE CASCADE,
            UNIQUE KEY uq_student_date (student_id, date)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)

    conn.commit()
    c.close()
    conn.close()
    print("[DB] MySQL database initialized successfully.")


# ── Student operations ────────────────────────────────────────────────────────

def save_student(name: str, roll_no: str, enc_front, enc_left, enc_right):
    """Insert a new student with their 3 face encodings."""
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("""
            INSERT INTO students
                (name, roll_no, encoding_front, encoding_left, encoding_right)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            name,
            roll_no,
            enc_front.tobytes() if enc_front is not None else None,
            enc_left.tobytes()  if enc_left  is not None else None,
            enc_right.tobytes() if enc_right is not None else None,
        ))
        conn.commit()
        student_id = c.lastrowid
        print(f"[DB] Student '{name}' ({roll_no}) saved with ID={student_id}.")
        return student_id
    except mysql.connector.IntegrityError:
        print(f"[DB] Roll number '{roll_no}' already exists.")
        return None
    except Error as e:
        print(f"[DB ERROR] save_student: {e}")
        return None
    finally:
        c.close()
        conn.close()


def load_all_students():
    """
    Return list of dicts:
      { id, name, roll_no, encodings: [np.array, ...] }
    Each student contributes up to 3 encodings (front / left / right).
    """
    conn = get_connection()
    c = conn.cursor(dictionary=True)
    c.execute("""
        SELECT id, name, roll_no,
               encoding_front, encoding_left, encoding_right
        FROM   students
    """)
    rows = c.fetchall()
    c.close()
    conn.close()

    students = []
    for row in rows:
        encodings = []
        for blob in [row["encoding_front"], row["encoding_left"], row["encoding_right"]]:
            if blob:
                # MySQL returns bytearray; convert to numpy float64 array (128-d)
                arr = np.frombuffer(bytes(blob), dtype=np.float64)
                encodings.append(arr)
        students.append({
            "id":        row["id"],
            "name":      row["name"],
            "roll_no":   row["roll_no"],
            "encodings": encodings,
        })
    return students


def update_student_encodings(roll_no: str, enc_front, enc_left, enc_right):
    """Re-register face encodings for an existing student."""
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("""
            UPDATE students
            SET    encoding_front  = %s,
                   encoding_left   = %s,
                   encoding_right  = %s,
                   registered_at   = CURRENT_TIMESTAMP
            WHERE  roll_no = %s
        """, (
            enc_front.tobytes() if enc_front is not None else None,
            enc_left.tobytes()  if enc_left  is not None else None,
            enc_right.tobytes() if enc_right is not None else None,
            roll_no,
        ))
        conn.commit()
        if c.rowcount:
            print(f"[DB] Encodings updated for roll_no='{roll_no}'.")
            return True
        print(f"[DB] Roll number '{roll_no}' not found.")
        return False
    except Error as e:
        print(f"[DB ERROR] update_student_encodings: {e}")
        return False
    finally:
        c.close()
        conn.close()


def delete_student(roll_no: str):
    """Remove a student and all their attendance records (CASCADE)."""
    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("DELETE FROM students WHERE roll_no = %s", (roll_no,))
        conn.commit()
        if c.rowcount:
            print(f"[DB] Student '{roll_no}' deleted.")
            return True
        print(f"[DB] Roll number '{roll_no}' not found.")
        return False
    except Error as e:
        print(f"[DB ERROR] delete_student: {e}")
        return False
    finally:
        c.close()
        conn.close()


def list_students():
    conn = get_connection()
    c = conn.cursor(dictionary=True)
    c.execute("""
        SELECT id, name, roll_no, registered_at
        FROM   students
        ORDER  BY roll_no
    """)
    rows = c.fetchall()
    c.close()
    conn.close()
    return rows


# ── Attendance operations ─────────────────────────────────────────────────────

def mark_attendance(student_id: int, name: str):
    """
    Mark attendance for today.
    Uses INSERT IGNORE so duplicate calls are silently skipped.
    """
    from datetime import date, datetime
    today = date.today().strftime("%Y-%m-%d")
    now   = datetime.now().strftime("%H:%M:%S")

    conn = get_connection()
    c = conn.cursor()
    try:
        c.execute("""
            INSERT IGNORE INTO attendance (student_id, date, time)
            VALUES (%s, %s, %s)
        """, (student_id, today, now))
        conn.commit()
        if c.rowcount:
            print(f"[ATTENDANCE] ✅  {name} marked Present at {now}")
            return True
        else:
            print(f"[ATTENDANCE] ℹ️   {name} already marked for today.")
            return False
    except Error as e:
        print(f"[DB ERROR] mark_attendance: {e}")
        return False
    finally:
        c.close()
        conn.close()


def get_attendance_report(target_date: str = None):
    """
    Fetch attendance for a given date (default = today).
    Returns list of dicts: { name, roll_no, time, status }.
    """
    from datetime import date
    if not target_date:
        target_date = date.today().strftime("%Y-%m-%d")

    conn = get_connection()
    c = conn.cursor(dictionary=True)
    c.execute("""
        SELECT s.name, s.roll_no, a.time, a.status
        FROM   attendance a
        JOIN   students   s ON a.student_id = s.id
        WHERE  a.date = %s
        ORDER  BY s.roll_no
    """, (target_date,))
    rows = c.fetchall()
    c.close()
    conn.close()
    return rows


def get_student_attendance_history(roll_no: str, limit: int = 30):
    """Return the last N attendance records for one student."""
    conn = get_connection()
    c = conn.cursor(dictionary=True)
    c.execute("""
        SELECT a.date, a.time, a.status
        FROM   attendance a
        JOIN   students   s ON a.student_id = s.id
        WHERE  s.roll_no = %s
        ORDER  BY a.date DESC
        LIMIT  %s
    """, (roll_no, limit))
    rows = c.fetchall()
    c.close()
    conn.close()
    return rows
