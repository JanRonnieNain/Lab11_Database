# ============================================================
# Activity 11 - Additional Exercise 1
# Course Enrollment Tracker
# Name: Jan Ronnie N. Nain
# Section: BSECE - 1B
# ============================================================

import sqlite3

# ============================================================
# DATABASE SETUP
# ============================================================

conn = sqlite3.connect("enrollment_tracker.db")
cursor = conn.cursor()

# Create students table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL UNIQUE
)
""")

# Create courses table
cursor.execute("""
CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_code TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL
)
""")

# Create enrollments junction table (many-to-many)
cursor.execute("""
CREATE TABLE IF NOT EXISTS enrollments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (course_id) REFERENCES courses(id),
    UNIQUE(student_id, course_id)
)
""")
conn.commit()

# ============================================================
# SEED DATA - Minimum 10 students, 5 courses, 15 enrollments
# ============================================================

# Insert 10 students
sample_students = [
    ("Jan Ronnie N. Nain",),
    ("Anna Reyes",),
    ("Carlos Dela Cruz",),
    ("Mika Santos",),
    ("Jose Rivera",),
    ("Liza Garcia",),
    ("Mark Bautista",),
    ("Sofia Torres",),
    ("Ryan Cruz",),
    ("Nina Villanueva",),
]
cursor.executemany(
    "INSERT OR IGNORE INTO students (full_name) VALUES (?)",
    sample_students
)

# Insert 5 courses
sample_courses = [
    ("BS ECE", "Electronics and Communications Engineering"),
    ("BS EE",  "Electrical Engineering"),
    ("BS COE", "Computer Engineering"),
    ("BS CE",  "Civil Engineering"),
    ("BS ME",  "Mechanical Engineering"),
]
cursor.executemany(
    "INSERT OR IGNORE INTO courses (course_code, description) VALUES (?, ?)",
    sample_courses
)
conn.commit()

# Insert 15 enrollments (student_id, course_id)
sample_enrollments = [
    (1, 1), (1, 3),
    (2, 1), (2, 2),
    (3, 3), (3, 5),
    (4, 4), (4, 1),
    (5, 2), (5, 4),
    (6, 3), (6, 5),
    (7, 1),
    (8, 2),
    (9, 4),
]
for student_id, course_id in sample_enrollments:
    try:
        cursor.execute(
            "INSERT INTO enrollments (student_id, course_id) VALUES (?, ?)",
            (student_id, course_id)
        )
    except sqlite3.IntegrityError:
        pass  # Skip duplicate enrollments silently
conn.commit()

# ============================================================
# HELPER FUNCTIONS
# ============================================================

def list_students():
    cursor.execute("SELECT id, full_name FROM students ORDER BY full_name")
    return cursor.fetchall()

def list_courses():
    cursor.execute("SELECT id, course_code, description FROM courses")
    return cursor.fetchall()

def enroll_student(student_id, course_id):
    """Enroll a student in a course. Warns on duplicate."""
    try:
        cursor.execute(
            "INSERT INTO enrollments (student_id, course_id) VALUES (?, ?)",
            (student_id, course_id)
        )
        conn.commit()
        print("✅ Enrollment successful!")
    except sqlite3.IntegrityError:
        print("⚠️  Warning: Student is already enrolled in this course.")

def courses_of_student(student_id):
    """List all courses a student is enrolled in."""
    cursor.execute("""
        SELECT c.course_code, c.description
        FROM enrollments e
        JOIN courses c ON e.course_id = c.id
        WHERE e.student_id = ?
        ORDER BY c.course_code
    """, (student_id,))
    return cursor.fetchall()

def students_in_course(course_id):
    """List all students enrolled in a specific course."""
    cursor.execute("""
        SELECT s.full_name
        FROM enrollments e
        JOIN students s ON e.student_id = s.id
        WHERE e.course_id = ?
        ORDER BY s.full_name
    """, (course_id,))
    return cursor.fetchall()

def add_student(full_name):
    """Add a new student."""
    try:
        cursor.execute(
            "INSERT INTO students (full_name) VALUES (?)", (full_name,)
        )
        conn.commit()
        print(f"✅ Student '{full_name}' added.")
    except sqlite3.IntegrityError:
        print(f"⚠️  Student '{full_name}' already exists.")

# ============================================================
# CLI MENU
# ============================================================

def main():
    while True:
        print("\n" + "=" * 50)
        print("   COURSE ENROLLMENT TRACKER")
        print("=" * 50)
        print("[1] View all students")
        print("[2] View all courses")
        print("[3] Enroll a student in a course")
        print("[4] View courses of a student")
        print("[5] View students in a course")
        print("[6] Add a new student")
        print("[0] Exit")
        print("-" * 50)

        choice = input("Enter choice: ").strip()

        if choice == "1":
            print("\n--- ALL STUDENTS ---")
            for s in list_students():
                print(f"  [{s[0]}] {s[1]}")

        elif choice == "2":
            print("\n--- ALL COURSES ---")
            for c in list_courses():
                print(f"  [{c[0]}] {c[1]} - {c[2]}")

        elif choice == "3":
            print("\n--- ENROLL STUDENT ---")
            for s in list_students():
                print(f"  [{s[0]}] {s[1]}")
            sid = int(input("Enter student ID: "))

            print()
            for c in list_courses():
                print(f"  [{c[0]}] {c[1]} - {c[2]}")
            cid = int(input("Enter course ID: "))

            enroll_student(sid, cid)

        elif choice == "4":
            print("\n--- COURSES OF A STUDENT ---")
            for s in list_students():
                print(f"  [{s[0]}] {s[1]}")
            sid = int(input("Enter student ID: "))
            results = courses_of_student(sid)
            if results:
                for r in results:
                    print(f"  {r[0]} - {r[1]}")
            else:
                print("  No enrollments found.")

        elif choice == "5":
            print("\n--- STUDENTS IN A COURSE ---")
            for c in list_courses():
                print(f"  [{c[0]}] {c[1]} - {c[2]}")
            cid = int(input("Enter course ID: "))
            results = students_in_course(cid)
            if results:
                for r in results:
                    print(f"  {r[0]}")
            else:
                print("  No students enrolled.")

        elif choice == "6":
            name = input("Enter full name of new student: ").strip()
            add_student(name)

        elif choice == "0":
            print("Exiting Enrollment Tracker. Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

    cursor.close()
    conn.close()

if __name__ == "__main__":
    main()
