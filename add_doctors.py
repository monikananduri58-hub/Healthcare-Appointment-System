
from database import get_connection
from werkzeug.security import generate_password_hash

SPECIALISTS = [
    {
        "department": "Cardiology",
        "description": "Heart and cardiovascular care",
        "doctors": [
            ("Dr. Arjun Rao", "arjun@healthcare.com", "Cardiologist", 12, 800),
            ("Dr. Sneha Reddy", "sneha@healthcare.com", "Heart Specialist", 8, 700)
        ]
    },
    {
        "department": "Ophthalmology",
        "description": "Eye care and vision treatment",
        "doctors": [
            ("Dr. Anil Kumar", "anil.eye@healthcare.com", "Eye Specialist", 10, 700),
            ("Dr. Priya Reddy", "priya.eye@healthcare.com", "Ophthalmologist", 7, 600)
        ]
    },
    {
        "department": "Dermatology",
        "description": "Skin and hair care",
        "doctors": [
            ("Dr. Rahul Verma", "rahul@healthcare.com", "Dermatologist", 9, 600),
            ("Dr. Ananya Rao", "ananya@healthcare.com", "Skin Specialist", 5, 500)
        ]
    },
    {
        "department": "Neurology",
        "description": "Brain and nervous system care",
        "doctors": [
            ("Dr. Kiran Kumar", "kiran@healthcare.com", "Neurologist", 10, 900),
            ("Dr. Priya Sharma", "priyasharma@healthcare.com", "Brain Specialist", 6, 750)
        ]
    },
    {
        "department": "Orthopedics",
        "description": "Bone, joint and muscle care",
        "doctors": [
            ("Dr. Vikram Singh", "vikram@healthcare.com", "Orthopedic Specialist", 11, 850),
            ("Dr. Meera Nair", "meera@healthcare.com", "Bone Specialist", 7, 700)
        ]
    },
    {
        "department": "General Medicine",
        "description": "General healthcare services",
        "doctors": [
            ("Dr. Ramesh Gupta", "ramesh@healthcare.com", "General Physician", 8, 500),
            ("Dr. Kavya Reddy", "kavya@healthcare.com", "General Physician", 4, 400)
        ]
    },
    {
        "department": "Pediatrics",
        "description": "Child healthcare services",
        "doctors": [
            ("Dr. Suresh Patel", "suresh@healthcare.com", "Child Specialist", 10, 650),
            ("Dr. Divya Menon", "divya@healthcare.com", "Pediatrician", 5, 500)
        ]
    },
    {
        "department": "ENT",
        "description": "Ear, nose and throat care",
        "doctors": [
            ("Dr. Naveen Kumar", "naveen.ent@healthcare.com", "ENT Specialist", 9, 650),
            ("Dr. Lakshmi Devi", "lakshmi.ent@healthcare.com", "ENT Surgeon", 6, 550)
        ]
    },
    {
        "department": "Dentistry",
        "description": "Dental and oral healthcare",
        "doctors": [
            ("Dr. Ajay Kumar", "ajay.dental@healthcare.com", "Dentist", 8, 500),
            ("Dr. Swathi Rao", "swathi.dental@healthcare.com", "Dental Surgeon", 6, 450)
        ]
    },
    {
        "department": "Gynecology",
        "description": "Women's reproductive healthcare",
        "doctors": [
            ("Dr. Pooja Sharma", "pooja.gyn@healthcare.com", "Gynecologist", 12, 800),
            ("Dr. Nisha Reddy", "nisha.gyn@healthcare.com", "Women's Health Specialist", 7, 650)
        ]
    },
    {
        "department": "Psychiatry",
        "description": "Mental and emotional healthcare",
        "doctors": [
            ("Dr. Rahul Mehta", "rahul.psy@healthcare.com", "Psychiatrist", 10, 900),
            ("Dr. Sita Rao", "sita.psy@healthcare.com", "Mental Health Specialist", 6, 700)
        ]
    },
    {
        "department": "Gastroenterology",
        "description": "Digestive system and stomach care",
        "doctors": [
            ("Dr. Mahesh Reddy", "mahesh.gastro@healthcare.com", "Gastroenterologist", 11, 850),
            ("Dr. Neha Kapoor", "neha.gastro@healthcare.com", "Digestive Health Specialist", 7, 700)
        ]
    },
    {
        "department": "Pulmonology",
        "description": "Lung and respiratory care",
        "doctors": [
            ("Dr. Sanjay Rao", "sanjay.pulmo@healthcare.com", "Pulmonologist", 10, 800),
            ("Dr. Asha Nair", "asha.pulmo@healthcare.com", "Respiratory Specialist", 6, 650)
        ]
    },
    {
        "department": "Nephrology",
        "description": "Kidney healthcare",
        "doctors": [
            ("Dr. Prakash Shah", "prakash.nephro@healthcare.com", "Nephrologist", 12, 900),
            ("Dr. Ritu Das", "ritu.nephro@healthcare.com", "Kidney Specialist", 7, 700)
        ]
    },
    {
        "department": "Urology",
        "description": "Urinary system healthcare",
        "doctors": [
            ("Dr. Harish Rao", "harish.uro@healthcare.com", "Urologist", 10, 850),
            ("Dr. Deepa Nair", "deepa.uro@healthcare.com", "Urology Specialist", 6, 700)
        ]
    },
    {
        "department": "Oncology",
        "description": "Cancer diagnosis and treatment",
        "doctors": [
            ("Dr. Anand Kumar", "anand.onco@healthcare.com", "Oncologist", 14, 1000),
            ("Dr. Maya Sen", "maya.onco@healthcare.com", "Cancer Specialist", 8, 900)
        ]
    }
]


def add_doctors():
    conn = get_connection()
    added = 0
    skipped = 0

    try:
        for item in SPECIALISTS:
            conn.execute("""
                INSERT OR IGNORE INTO departments
                (department_name, description)
                VALUES (?, ?)
            """, (item["department"], item["description"]))

            department = conn.execute("""
                SELECT id FROM departments
                WHERE department_name = ?
            """, (item["department"],)).fetchone()

            for name, email, specialization, experience, fee in item["doctors"]:
                user = conn.execute("""
                    SELECT id, role FROM users WHERE email = ?
                """, (email,)).fetchone()

                if user:
                    if user["role"] != "doctor":
                        print(f"Skipped {email}: email belongs to another role.")
                        skipped += 1
                        continue
                    user_id = user["id"]
                else:
                    cursor = conn.execute("""
                        INSERT INTO users (name, email, password, role)
                        VALUES (?, ?, ?, 'doctor')
                    """, (
                        name,
                        email,
                        generate_password_hash("Doctor@123")
                    ))
                    user_id = cursor.lastrowid

                profile = conn.execute("""
                    SELECT id FROM doctors WHERE user_id = ?
                """, (user_id,)).fetchone()

                if profile:
                    skipped += 1
                    continue

                conn.execute("""
                    INSERT INTO doctors
                    (user_id, department_id, specialization,
                     experience, consultation_fee, available_days)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    user_id,
                    department["id"],
                    specialization,
                    experience,
                    fee,
                    "Monday, Tuesday, Wednesday, Thursday, Friday, Saturday"
                ))

                added += 1
                print(f"Added: {name} - {specialization}")

        conn.commit()
        print("\nDoctor database setup completed!")
        print("New doctors added:", added)
        print("Existing/skipped doctors:", skipped)

    except Exception as error:
        conn.rollback()
        print("Error:", error)

    finally:
        conn.close()


if __name__ == "__main__":
    add_doctors()

