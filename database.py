
import sqlite3

DATABASE_NAME = "healthcare.db"


def get_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Users Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            phone TEXT,
            role TEXT NOT NULL
                CHECK(role IN ('patient', 'doctor', 'admin')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 2. Departments Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS departments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            department_name TEXT UNIQUE NOT NULL,
            description TEXT
        )
    """)

    # 3. Doctors Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            department_id INTEGER NOT NULL,
            specialization TEXT NOT NULL,
            experience INTEGER DEFAULT 0,
            consultation_fee REAL DEFAULT 0,
            available_days TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(department_id) REFERENCES departments(id),
            CHECK(experience >= 0),
            CHECK(consultation_fee >= 0)
        )
    """)

    # 4. Appointments Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            appointment_date TEXT NOT NULL,
            appointment_time TEXT NOT NULL,
            reason TEXT,
            status TEXT DEFAULT 'Pending'
                CHECK(status IN ('Pending', 'Confirmed',
                                 'Rejected', 'Cancelled')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(patient_id) REFERENCES users(id),
            FOREIGN KEY(doctor_id) REFERENCES doctors(id),

            UNIQUE(doctor_id, appointment_date, appointment_time)
        )
    """)
    cursor.execute("""
    CREATE UNIQUE INDEX IF NOT EXISTS
    unique_active_doctor_slot
    ON appointments(
        doctor_id,
        appointment_date,
        appointment_time
    )
    WHERE status IN ('Pending', 'Confirmed')
""")

    # Insert default departments
    departments = [
        ("Cardiology", "Heart and cardiovascular care"),
        ("Neurology", "Brain and nervous system care"),
        ("Dermatology", "Skin and hair care"),
        ("Orthopedics", "Bone and joint care"),
        ("General Medicine", "General healthcare services"),
        ("Pediatrics", "Child healthcare")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO departments
        (department_name, description)
        VALUES (?, ?)
    """, departments)

    # Create indexes for faster searches
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_appointments_patient
        ON appointments(patient_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_appointments_doctor
        ON appointments(doctor_id)
    """)

    conn.commit()
    conn.close()

    print("Database created successfully!")
    print("All four tables are ready.")
    print("Default departments inserted successfully.")


if __name__ == "__main__":
    create_tables()
