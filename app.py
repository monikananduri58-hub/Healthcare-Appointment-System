from datetime import datetime, date
import sqlite3

from flask import (
    Flask, render_template, request,
    redirect, url_for, session, flash
)
from werkzeug.security import (
    generate_password_hash, check_password_hash
)
from database import get_connection, create_tables
from functools import wraps
import os

app = Flask(__name__)

# Secret key for session security
app.secret_key = os.environ.get(
    "SECRET_KEY", "healthcare-development-secret-change-me"
)

# Create database tables if they don't exist
create_tables()


# -------------------------------
# LOGIN REQUIRED DECORATOR
# -------------------------------

def patient_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session or session.get("role") != "patient":
            flash("Please login as a patient first.", "error")
            return redirect(url_for("login"))
        return function(*args, **kwargs)
    return wrapper


# -------------------------------
# HOME PAGE
# -------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# -------------------------------
# PATIENT REGISTRATION
# -------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("Please fill in all required fields.", "error")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)

        conn = get_connection()

        try:
            conn.execute("""
                INSERT INTO users
                (name, email, password, phone, role)
                VALUES (?, ?, ?, ?, ?)
            """, (name, email, hashed_password, phone, "patient"))

            conn.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for("login"))

        except Exception as error:
            if "UNIQUE constraint failed" in str(error):
                flash("This email is already registered.", "error")
            else:
                flash("Registration failed. Please try again.", "error")

            return redirect(url_for("register"))

        finally:
            conn.close()

    return render_template("register.html")


# -------------------------------
# PATIENT LOGIN
# -------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_connection()

        try:
            user = conn.execute("""
                SELECT * FROM users
                WHERE email = ?
            """, (email,)).fetchone()
        finally:
            conn.close()

        if user and check_password_hash(user["password"], password):

            if user["role"] != "patient":
                flash("This portal is currently for patients.", "error")
                return redirect(url_for("login"))

            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]

            flash("Login successful!", "success")
            return redirect(url_for("patient_dashboard"))

        flash("Invalid email or password.", "error")
        return redirect(url_for("login"))

    return render_template("login.html")


# -------------------------------
# PATIENT DASHBOARD
# -------------------------------


@app.route("/patient-dashboard")
@patient_required
def patient_dashboard():
    conn = get_connection()

    try:
        appointments = conn.execute("""
            SELECT appointments.id,
                   appointments.appointment_date,
                   appointments.appointment_time,
                   appointments.reason,
                   appointments.status,
                   users.name AS doctor_name,
                   doctors.specialization
            FROM appointments
            JOIN doctors
                ON appointments.doctor_id = doctors.id
            JOIN users
                ON doctors.user_id = users.id
            WHERE appointments.patient_id = ?
            ORDER BY appointments.appointment_date DESC,
                     appointments.appointment_time DESC
        """, (session["user_id"],)).fetchall()

    finally:
        conn.close()

    return render_template(
        "patient_dashboard.html",
        name=session["name"],
        appointments=appointments
    )



# -------------------------------
# DOCTOR LISTING
# -------------------------------


@app.route("/doctors")
def doctors():
    search = request.args.get("search", "").strip().lower()

    keywords = {
        "eyes": ["eye", "ophthalmology", "ophthalmologist", "vision"],
        "eye": ["eye", "ophthalmology", "ophthalmologist", "vision"],
        "heart": ["heart", "cardiology", "cardiologist"],
        "skin": ["skin", "dermatology", "dermatologist"],
        "brain": ["brain", "neurology", "neurologist"],
        "bones": ["bone", "orthopedics", "orthopedic"],
        "teeth": ["teeth", "tooth", "dental", "dentist", "dentistry"],
        "ear": ["ear", "ent"],
        "nose": ["nose", "ent"],
        "throat": ["throat", "ent"],
        "children": ["children", "child", "pediatrics", "pediatrician"],
        "stomach": ["stomach", "digestive", "gastroenterology"],
        "lungs": ["lungs", "lung", "pulmonology", "respiratory"],
        "kidney": ["kidney", "nephrology", "nephrologist"],
        "urine": ["urinary", "urology", "urologist"],
        "women": ["women", "gynecology", "gynecologist"],
        "mental": ["mental", "psychiatry", "psychiatrist"],
        "cancer": ["cancer", "oncology", "oncologist"]
    }

    words = keywords.get(search, [search]) if search else []

    conn = get_connection()
    try:
        query = """
            SELECT doctors.id AS doctor_id,
                   users.name,
                   doctors.specialization,
                   doctors.experience,
                   doctors.consultation_fee,
                   departments.department_name
            FROM doctors
            JOIN users ON doctors.user_id = users.id
            JOIN departments
                ON doctors.department_id = departments.id
        """

        values = []

        if words:
            conditions = []
            for word in words:
                conditions.append("""
                    (LOWER(users.name) LIKE ?
                     OR LOWER(doctors.specialization) LIKE ?
                     OR LOWER(departments.department_name) LIKE ?)
                """)
                pattern = f"%{word}%"
                values.extend([pattern, pattern, pattern])

            query += " WHERE " + " OR ".join(conditions)

        query += " ORDER BY departments.department_name, users.name"
        doctor_list = conn.execute(query, values).fetchall()

    finally:
        conn.close()

    return render_template(
        "doctors.html",
        doctors=doctor_list,
        search=search
    )


@app.route("/book/<int:doctor_id>", methods=["GET", "POST"])
@patient_required
def book_appointment(doctor_id):
    conn = get_connection()

    try:
        doctor = conn.execute("""
            SELECT doctors.id AS doctor_id,
                   users.name,
                   doctors.specialization,
                   doctors.consultation_fee
            FROM doctors
            JOIN users ON doctors.user_id = users.id
            WHERE doctors.id = ?
        """, (doctor_id,)).fetchone()

        if not doctor:
            flash("Doctor not found.", "error")
            return redirect(url_for("doctors"))

        if request.method == "POST":
            selected_date = request.form.get("appointment_date", "")
            selected_time = request.form.get("appointment_time", "")
            reason = request.form.get("reason", "").strip()

            try:
                appointment_day = datetime.strptime(
                    selected_date, "%Y-%m-%d"
                ).date()
                datetime.strptime(selected_time, "%H:%M")
            except ValueError:
                flash("Please select a valid date and time.", "error")
                return redirect(url_for(
                    "book_appointment", doctor_id=doctor_id
                ))

            if appointment_day < date.today():
                flash("Please select today or a future date.", "error")
                return redirect(url_for(
                    "book_appointment", doctor_id=doctor_id
                ))

            try:
                cursor = conn.execute("""
                    INSERT INTO appointments
                    (patient_id, doctor_id, appointment_date,
                     appointment_time, reason, status)
                    VALUES (?, ?, ?, ?, ?, 'Pending')
                """, (
                    session["user_id"],
                    doctor_id,
                    selected_date,
                    selected_time,
                    reason
                ))

                conn.commit()
                appointment_id = cursor.lastrowid

                return redirect(url_for(
                    "booking_confirmation",
                    appointment_id=appointment_id
                ))

            except sqlite3.IntegrityError:
                conn.rollback()
                flash(
                    "This doctor is already booked at that time. "
                    "Please choose another slot.",
                    "error"
                )

        return render_template(
            "book_appointment.html",
            doctor=doctor,
            min_date=date.today().isoformat()
        )

    finally:
        conn.close()


@app.route("/booking-confirmation/<int:appointment_id>")
@patient_required
def booking_confirmation(appointment_id):
    conn = get_connection()

    try:
        appointment = conn.execute("""
            SELECT appointments.*,
                   users.name AS doctor_name,
                   doctors.specialization
            FROM appointments
            JOIN doctors
                ON appointments.doctor_id = doctors.id
            JOIN users
                ON doctors.user_id = users.id
            WHERE appointments.id = ?
              AND appointments.patient_id = ?
        """, (appointment_id, session["user_id"])).fetchone()

    finally:
        conn.close()

    if not appointment:
        flash("Appointment not found.", "error")
        return redirect(url_for("patient_dashboard"))

    return render_template(
        "booking_confirmation.html",
        appointment=appointment
    )



# -------------------------------
# LOGOUT
# -------------------------------

@app.route("/logout")
def logout():

    session.clear()
    flash("You have logged out successfully.", "success")

    return redirect(url_for("home"))


# -------------------------------
# RUN APPLICATION
# -------------------------------

if __name__ == "__main__":
    app.run(debug=True)
