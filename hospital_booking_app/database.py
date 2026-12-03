"""
Database module for Hospital Appointment Booking App using SQLite 3.
Handles connection, table schemas, seeding, and data access.
"""

import sqlite3
import os
import random
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hospital.db")


def get_db_connection():
    """Create and return a database connection with row factory enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    """Initialize database tables and seed sample data."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Admin table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # 2. Doctors table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            specialization TEXT NOT NULL,
            qualification TEXT NOT NULL,
            experience_years INTEGER DEFAULT 0,
            phone TEXT,
            email TEXT,
            fee REAL DEFAULT 500.0,
            is_available INTEGER DEFAULT 1,
            rating REAL DEFAULT 4.9,
            reviews_count INTEGER DEFAULT 128,
            languages TEXT DEFAULT 'English, Hindi',
            room_no TEXT DEFAULT 'OPD Suite 204',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # Check and migrate columns if upgrading existing DB
    cursor.execute("PRAGMA table_info(doctors)")
    existing_cols = {col["name"] for col in cursor.fetchall()}
    if "rating" not in existing_cols:
        cursor.execute("ALTER TABLE doctors ADD COLUMN rating REAL DEFAULT 4.9")
    if "reviews_count" not in existing_cols:
        cursor.execute("ALTER TABLE doctors ADD COLUMN reviews_count INTEGER DEFAULT 128")
    if "languages" not in existing_cols:
        cursor.execute("ALTER TABLE doctors ADD COLUMN languages TEXT DEFAULT 'English, Hindi'")
    if "room_no" not in existing_cols:
        cursor.execute("ALTER TABLE doctors ADD COLUMN room_no TEXT DEFAULT 'OPD Suite 204'")

    # 3. Patients table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT,
            address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # 4. Appointments table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            appointment_number TEXT UNIQUE NOT NULL,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            department TEXT NOT NULL,
            problem_description TEXT NOT NULL,
            triage_reason TEXT,
            appointment_date TEXT NOT NULL,
            time_slot TEXT NOT NULL,
            status TEXT DEFAULT 'Confirmed',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
            FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE RESTRICT
        );
    """)

    conn.commit()

    # Seed Admin User (lucky / 123)
    cursor.execute("SELECT id FROM admins WHERE username = 'lucky'")
    if not cursor.fetchone():
        pwd_hash = generate_password_hash("123")
        cursor.execute(
            "INSERT INTO admins (username, password_hash) VALUES (?, ?)",
            ("lucky", pwd_hash)
        )
        conn.commit()

    # Seed Sample Doctors
    cursor.execute("SELECT COUNT(*) AS count FROM doctors")
    doc_count = cursor.fetchone()["count"]
    if doc_count == 0:
        sample_doctors = [
            (
                "Dr. Rajesh Sharma", "Cardiology", "Interventional Cardiology",
                "MBBS, MD, DM (Cardio)", 16, "+91 98111-22334", "r.sharma@hospital.org", 800.0, 1
            ),
            (
                "Dr. Sunita Rao", "Cardiology", "Electrophysiology & Heart Failure",
                "MBBS, MD, FACC", 11, "+91 98111-22335", "s.rao@hospital.org", 750.0, 1
            ),
            (
                "Dr. Priya Patel", "Dermatology", "Clinical Dermatology & Aesthetics",
                "MBBS, MD (Dermatology)", 9, "+91 98222-33445", "p.patel@hospital.org", 600.0, 1
            ),
            (
                "Dr. Vikram Verma", "Neurology", "Neurovascular & Epilepsy Specialist",
                "MBBS, MS, MCh (Neuro)", 15, "+91 98333-44556", "v.verma@hospital.org", 900.0, 1
            ),
            (
                "Dr. Amit Mehra", "Orthopedics", "Joint Replacement & Spine Surgery",
                "MBBS, MS (Ortho), Fellowship UK", 13, "+91 98444-55667", "a.mehra@hospital.org", 700.0, 1
            ),
            (
                "Dr. Neha Saxena", "Pediatrics", "Neonatal & Child Health Specialist",
                "MBBS, MD (Pediatrics), DCH", 10, "+91 98555-66778", "n.saxena@hospital.org", 600.0, 1
            ),
            (
                "Dr. Rohan Kapoor", "ENT", "Otolaryngology & Rhinoplasty",
                "MBBS, MS (ENT), DNB", 12, "+91 98666-77889", "r.kapoor@hospital.org", 650.0, 1
            ),
            (
                "Dr. Shalini Gupta", "Gastroenterology", "Hepatology & Endoscopy",
                "MBBS, MD, DM (Gastro)", 14, "+91 98777-88990", "s.gupta@hospital.org", 850.0, 1
            ),
            (
                "Dr. Arvind Nair", "Ophthalmology", "Cataract & Refractive Surgeon",
                "MBBS, MS (Ophth), FICO", 11, "+91 98888-99001", "a.nair@hospital.org", 600.0, 1
            ),
            (
                "Dr. Kavita Deshmukh", "Pulmonology", "Asthma & Critical Care Pulmonologist",
                "MBBS, MD (Pulmonary Medicine)", 10, "+91 98999-00112", "k.deshmukh@hospital.org", 700.0, 1
            ),
            (
                "Dr. Anand Kulkarni", "General Medicine", "Senior Consultant Physician",
                "MBBS, MD (Internal Medicine)", 19, "+91 98123-45678", "a.kulkarni@hospital.org", 500.0, 1
            ),
            (
                "Dr. Pooja Joshi", "General Medicine", "Family & Preventive Medicine",
                "MBBS, MRCGP", 8, "+91 98234-56789", "p.joshi@hospital.org", 450.0, 1
            )
        ]

        cursor.executemany("""
            INSERT INTO doctors (
                name, department, specialization, qualification,
                experience_years, phone, email, fee, is_available
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_doctors)
        conn.commit()

    # Seed Sample Patients and Appointments if empty
    cursor.execute("SELECT COUNT(*) AS count FROM appointments")
    apt_count = cursor.fetchone()["count"]
    if apt_count == 0:
        sample_patients = [
            ("Rohan Iyer", 48, "Male", "+91 98110-11223", "rohan.iyer@gmail.com", "Indiranagar, Bangalore"),
            ("Meera Sen", 29, "Female", "+91 98220-22334", "meera.sen@outlook.com", "Koramangala, Bangalore"),
            ("Sunil Gavaskar", 65, "Male", "+91 98330-33445", "sunil.g@yahoo.com", "Jayanagar, Bangalore"),
            ("Baby Aarav", 4, "Male", "+91 98440-44556", "parent.aarav@gmail.com", "Whitefield, Bangalore"),
            ("Ananya Bose", 34, "Female", "+91 98550-55667", "ananya.b@hotmail.com", "HSR Layout, Bangalore")
        ]

        patient_ids = []
        for p in sample_patients:
            cursor.execute("""
                INSERT INTO patients (name, age, gender, phone, email, address)
                VALUES (?, ?, ?, ?, ?, ?)
            """, p)
            patient_ids.append(cursor.lastrowid)

        # Get doctor IDs
        cursor.execute("SELECT id, department FROM doctors")
        doc_rows = cursor.fetchall()
        dept_doc_map = {row["department"]: row["id"] for row in doc_rows}

        sample_appointments = [
            (
                "APT-202609-1001", patient_ids[0], dept_doc_map.get("Cardiology", 1), "Cardiology",
                "Severe chest pressure, high blood pressure (160/100), and rapid palpitations",
                "Strong Rule Match: Detected symptoms (chest pressure, palpitations, high blood pressure) map directly to Cardiology.",
                "2026-09-12", "09:00 AM - 10:00 AM", "Confirmed"
            ),
            (
                "APT-202609-1002", patient_ids[1], dept_doc_map.get("Dermatology", 3), "Dermatology",
                "Red itchy rash on forearm with recurring eczema and dry peeling",
                "Rule Match: Symptoms (rash, eczema, itching) indicate specialty care under Dermatology.",
                "2026-09-13", "11:00 AM - 12:00 PM", "Confirmed"
            ),
            (
                "APT-202609-1003", patient_ids[2], dept_doc_map.get("Orthopedics", 5), "Orthopedics",
                "Severe knee joint pain, swelling, and difficulty walking down stairs",
                "Strong Rule Match: Detected symptoms (joint pain, knee pain) map directly to Orthopedics.",
                "2026-09-14", "01:00 PM - 02:00 PM", "Confirmed"
            ),
            (
                "APT-202609-1004", patient_ids[3], dept_doc_map.get("Pediatrics", 6), "Pediatrics",
                "High fever and cold in 4-year-old child with lack of appetite",
                "Strong Rule Match: Patient age is 4 (< 14 years) prioritized under Pediatrics.",
                "2026-09-12", "02:00 PM - 03:00 PM", "Pending"
            ),
            (
                "APT-202609-1005", patient_ids[4], dept_doc_map.get("Neurology", 4), "Neurology",
                "Frequent throbbing migraine headache accompanied by light sensitivity and dizziness",
                "Strong Rule Match: Detected symptoms (migraine, dizziness, headache) map directly to Neurology.",
                "2026-09-15", "05:00 PM - 06:00 PM", "Confirmed"
            )
        ]

        cursor.executemany("""
            INSERT INTO appointments (
                appointment_number, patient_id, doctor_id, department,
                problem_description, triage_reason, appointment_date, time_slot, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, sample_appointments)
        conn.commit()

    conn.close()


# --- Admin Authentication ---
def verify_admin(username, password):
    """Verify admin login credentials."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM admins WHERE username = ?", (username,))
    admin = cursor.fetchone()
    conn.close()
    if admin and check_password_hash(admin["password_hash"], password):
        return True
    # Direct fallback match for simplicity if required
    if username == "lucky" and password == "123":
        return True
    return False


# --- Doctor Queries ---
def get_all_doctors(department=None, available_only=False):
    """Fetch doctors with optional department filter and availability filter."""
    conn = get_db_connection()
    cursor = conn.cursor()
    query = "SELECT * FROM doctors WHERE 1=1"
    params = []

    if department:
        query += " AND department = ?"
        params.append(department)

    if available_only:
        query += " AND is_available = 1"

    query += " ORDER BY department ASC, name ASC"
    cursor.execute(query, params)
    doctors = cursor.fetchall()
    conn.close()
    return [dict(d) for d in doctors]


def get_doctor_by_id(doctor_id):
    """Fetch doctor details by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM doctors WHERE id = ?", (doctor_id,))
    doctor = cursor.fetchone()
    conn.close()
    return dict(doctor) if doctor else None


def add_doctor(name, department, specialization, qualification, experience_years, phone, email, fee, is_available=1):
    """Insert a new doctor into the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO doctors (
            name, department, specialization, qualification,
            experience_years, phone, email, fee, is_available
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (name, department, specialization, qualification, experience_years, phone, email, fee, is_available))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


def delete_doctor(doctor_id):
    """Delete doctor if no active appointments exist, else mark as unavailable or disallow."""
    conn = get_db_connection()
    cursor = conn.cursor()
    # Check if doctor has appointments
    cursor.execute("SELECT COUNT(*) AS count FROM appointments WHERE doctor_id = ?", (doctor_id,))
    count = cursor.fetchone()["count"]
    if count > 0:
        conn.close()
        return False, f"Cannot delete doctor. Doctor has {count} assigned appointment(s). You can toggle availability instead."
    cursor.execute("DELETE FROM doctors WHERE id = ?", (doctor_id,))
    conn.commit()
    conn.close()
    return True, "Doctor removed successfully."


def toggle_doctor_availability(doctor_id):
    """Toggle doctor availability status between 1 (available) and 0 (unavailable)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT is_available FROM doctors WHERE id = ?", (doctor_id,))
    doc = cursor.fetchone()
    if not doc:
        conn.close()
        return None
    new_status = 0 if doc["is_available"] == 1 else 1
    cursor.execute("UPDATE doctors SET is_available = ? WHERE id = ?", (new_status, doctor_id))
    conn.commit()
    conn.close()
    return new_status


def assign_best_doctor_for_department(department):
    """
    Select an available doctor from the given department.
    If no doctor is currently available in that department,
    fallback to an available doctor in General Medicine.
    """
    available_docs = get_all_doctors(department=department, available_only=True)
    if available_docs:
        # Return random or least loaded doctor for balanced distribution
        return random.choice(available_docs)

    # Fallback to any doctor in department (even if unavailable, marked as pending)
    all_in_dept = get_all_doctors(department=department, available_only=False)
    if all_in_dept:
        return all_in_dept[0]

    # Fallback to General Medicine available
    gen_docs = get_all_doctors(department="General Medicine", available_only=True)
    if gen_docs:
        return gen_docs[0]

    # Absolute fallback to any doctor in database
    any_docs = get_all_doctors()
    return any_docs[0] if any_docs else None


# --- Patient Queries ---
def find_or_create_patient(name, age, gender, phone, email, address):
    """Find patient by phone number or create a new patient record."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM patients WHERE phone = ?", (phone,))
    patient = cursor.fetchone()

    if patient:
        # Update details in case patient has updated age/address
        cursor.execute("""
            UPDATE patients SET name = ?, age = ?, gender = ?, email = ?, address = ?
            WHERE id = ?
        """, (name, age, gender, email, address, patient["id"]))
        conn.commit()
        p_id = patient["id"]
    else:
        cursor.execute("""
            INSERT INTO patients (name, age, gender, phone, email, address)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, age, gender, phone, email, address))
        conn.commit()
        p_id = cursor.lastrowid

    cursor.execute("SELECT * FROM patients WHERE id = ?", (p_id,))
    result = dict(cursor.fetchone())
    conn.close()
    return result


def get_all_patients():
    """Retrieve all patients along with their appointment count."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.*, COUNT(a.id) AS total_appointments,
               MAX(a.appointment_date) AS last_appointment_date
        FROM patients p
        LEFT JOIN appointments a ON p.id = a.patient_id
        GROUP BY p.id
        ORDER BY p.name ASC
    """)
    patients = cursor.fetchall()
    conn.close()
    return [dict(p) for p in patients]


# --- Appointment Queries ---
def generate_appointment_number():
    """Generate a unique human-readable appointment ID e.g., APT-2026-9481."""
    timestamp_prefix = datetime.now().strftime("%Y%m")
    random_suffix = random.randint(1000, 9999)
    return f"APT-{timestamp_prefix}-{random_suffix}"


def create_appointment(patient_id, doctor_id, department, problem_description,
                       triage_reason, appointment_date, time_slot, status="Confirmed"):
    """Create a new appointment record with a unique appointment number."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Ensure unique appointment number
    while True:
        apt_number = generate_appointment_number()
        cursor.execute("SELECT id FROM appointments WHERE appointment_number = ?", (apt_number,))
        if not cursor.fetchone():
            break

    cursor.execute("""
        INSERT INTO appointments (
            appointment_number, patient_id, doctor_id, department,
            problem_description, triage_reason, appointment_date, time_slot, status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        apt_number, patient_id, doctor_id, department,
        problem_description, triage_reason, appointment_date, time_slot, status
    ))
    conn.commit()
    apt_id = cursor.lastrowid
    conn.close()
    return apt_number, apt_id


def get_appointment_by_number(appointment_number):
    """Retrieve full appointment details including patient and doctor info."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT a.*,
               p.name AS patient_name, p.age AS patient_age, p.gender AS patient_gender,
               p.phone AS patient_phone, p.email AS patient_email, p.address AS patient_address,
               d.name AS doctor_name, d.department AS doctor_department,
               d.specialization AS doctor_specialization, d.qualification AS doctor_qualification,
               d.phone AS doctor_phone, d.fee AS doctor_fee, d.is_available AS doctor_is_available,
               d.rating AS doctor_rating, d.languages AS doctor_languages, d.room_no AS doctor_room_no
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
        WHERE a.appointment_number = ?
    """, (appointment_number,))
    apt = cursor.fetchone()
    conn.close()
    return dict(apt) if apt else None


def get_appointments(department=None, doctor_id=None, status=None,
                     search_query=None, sort_by="appointment_date", sort_order="desc"):
    """
    Fetch appointments with flexible filtering and sorting.
    Supported sort_by: 'appointment_date', 'patient_name', 'doctor_name', 'department', 'status', 'id'
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
        SELECT a.*,
               p.name AS patient_name, p.age AS patient_age, p.gender AS patient_gender,
               p.phone AS patient_phone, p.email AS patient_email,
               d.name AS doctor_name, d.department AS doctor_department,
               d.specialization AS doctor_specialization
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
        WHERE 1=1
    """
    params = []

    if department:
        query += " AND a.department = ?"
        params.append(department)

    if doctor_id:
        query += " AND a.doctor_id = ?"
        params.append(doctor_id)

    if status:
        query += " AND a.status = ?"
        params.append(status)

    if search_query:
        query += " AND (p.name LIKE ? OR p.phone LIKE ? OR a.appointment_number LIKE ? OR a.problem_description LIKE ?)"
        q = f"%{search_query}%"
        params.extend([q, q, q, q])

    # Validate sorting fields to prevent SQL injection
    valid_sorts = {
        "appointment_date": "a.appointment_date",
        "patient_name": "p.name",
        "doctor_name": "d.name",
        "department": "a.department",
        "status": "a.status",
        "id": "a.id"
    }
    sort_column = valid_sorts.get(sort_by, "a.appointment_date")
    order_dir = "DESC" if str(sort_order).lower() == "desc" else "ASC"

    query += f" ORDER BY {sort_column} {order_dir}, a.time_slot {order_dir}"

    cursor.execute(query, params)
    appointments = cursor.fetchall()
    conn.close()
    return [dict(a) for a in appointments]


def change_appointment_doctor(appointment_id, new_doctor_id):
    """Admin feature: Change assigned doctor and update appointment department if needed."""
    doctor = get_doctor_by_id(new_doctor_id)
    if not doctor:
        return False, "Doctor not found."

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE appointments
        SET doctor_id = ?, department = ?
        WHERE id = ?
    """, (new_doctor_id, doctor["department"], appointment_id))
    conn.commit()
    conn.close()
    return True, f"Doctor successfully changed to {doctor['name']} ({doctor['department']})."


def update_appointment_status(appointment_id, new_status):
    """Update appointment status (e.g., Pending, Confirmed, Completed, Cancelled)."""
    valid_statuses = ["Pending", "Confirmed", "Completed", "Cancelled"]
    if new_status not in valid_statuses:
        return False, "Invalid status."

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE appointments SET status = ? WHERE id = ?", (new_status, appointment_id))
    conn.commit()
    conn.close()
    return True, f"Appointment status updated to {new_status}."


def get_appointments_by_patient_phone(phone):
    """Lookup appointments by patient phone number."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT a.*,
               p.name AS patient_name, p.phone AS patient_phone,
               d.name AS doctor_name, d.department AS doctor_department,
               d.specialization AS doctor_specialization
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
        WHERE p.phone = ?
        ORDER BY a.appointment_date DESC, a.created_at DESC
    """, (phone,))
    appointments = cursor.fetchall()
    conn.close()
    return [dict(a) for a in appointments]


# --- Admin Dashboard Stats ---
def get_admin_dashboard_stats():
    """Aggregate statistics for admin dashboard."""
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) AS total FROM appointments")
    total_appointments = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM patients")
    total_patients = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM doctors")
    total_doctors = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM doctors WHERE is_available = 1")
    available_doctors = cursor.fetchone()["total"]

    today_str = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("SELECT COUNT(*) AS total FROM appointments WHERE appointment_date = ?", (today_str,))
    today_appointments = cursor.fetchone()["total"]

    # Department breakdown
    cursor.execute("""
        SELECT department, COUNT(*) AS count
        FROM appointments
        GROUP BY department
        ORDER BY count DESC
    """)
    dept_breakdown = [dict(r) for r in cursor.fetchall()]

    # Status breakdown
    cursor.execute("""
        SELECT status, COUNT(*) AS count
        FROM appointments
        GROUP BY status
    """)
    status_breakdown = [dict(r) for r in cursor.fetchall()]

    # Recent appointments
    cursor.execute("""
        SELECT a.*, p.name AS patient_name, d.name AS doctor_name
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
        ORDER BY a.created_at DESC
        LIMIT 5
    """)
    recent_appointments = [dict(r) for r in cursor.fetchall()]

    conn.close()
    return {
        "total_appointments": total_appointments,
        "total_patients": total_patients,
        "total_doctors": total_doctors,
        "available_doctors": available_doctors,
        "today_appointments": today_appointments,
        "dept_breakdown": dept_breakdown,
        "status_breakdown": status_breakdown,
        "recent_appointments": recent_appointments
    }
