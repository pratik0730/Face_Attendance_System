import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "database"
DB_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DB_DIR / "attendance.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                enrollment_no TEXT UNIQUE NOT NULL,
                course TEXT NOT NULL,
                semester TEXT NOT NULL,
                face_encoding BLOB
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'PRESENT',
                FOREIGN KEY(student_id) REFERENCES students(student_id),
                UNIQUE(student_id, date)
            )
        """)


def add_student(name, enrollment_no, course, semester, face_encoding=None):
    try:
        with get_connection() as connection:
            connection.execute("""
                INSERT INTO students
                    (name, enrollment_no, course, semester, face_encoding)
                VALUES (?, ?, ?, ?, ?)
            """, (name, enrollment_no, course, semester, face_encoding))
        return True, "Student registered successfully."
    except sqlite3.IntegrityError as exc:
        if "enrollment_no" in str(exc).lower():
            return False, "Enrollment number already exists."
        return False, f"Could not register student: {exc}"


def get_students():
    with get_connection() as connection:
        return connection.execute("""
            SELECT student_id, name, enrollment_no, course, semester
            FROM students
            ORDER BY student_id DESC
        """).fetchall()


def get_student_count():
    with get_connection() as connection:
        return connection.execute("SELECT COUNT(*) FROM students").fetchone()[0]


def get_today_attendance_count(date):
    with get_connection() as connection:
        return connection.execute("""
            SELECT COUNT(*)
            FROM attendance
            WHERE date = ? AND status = 'PRESENT'
        """, (date,)).fetchone()[0]


def mark_attendance(student_id, date, time):
    try:
        with get_connection() as connection:
            connection.execute("""
                INSERT INTO attendance
                    (student_id, date, time, status)
                VALUES (?, ?, ?, 'PRESENT')
            """, (student_id, date, time))
        return True, "Attendance marked."
    except sqlite3.IntegrityError as exc:
        if "UNIQUE" in str(exc).upper():
            return False, "Attendance already marked today."
        return False, f"Could not mark attendance: {exc}"


def get_attendance():
    with get_connection() as connection:
        return connection.execute("""
            SELECT
                attendance.attendance_id,
                students.name,
                students.enrollment_no,
                attendance.date,
                attendance.time,
                attendance.status
            FROM attendance
            INNER JOIN students
                ON attendance.student_id = students.student_id
            ORDER BY attendance.date DESC, attendance.time DESC
        """).fetchall()


def get_students_with_faces():
    """Return registered students with valid stored face encodings."""
    with get_connection() as connection:
        rows = connection.execute("""
            SELECT student_id, name, enrollment_no, face_encoding
            FROM students
            WHERE face_encoding IS NOT NULL
        """).fetchall()

    return [
        {
            "student_id": row[0],
            "name": row[1],
            "enrollment_no": row[2],
            "face_encoding": row[3],
        }
        for row in rows
    ]
