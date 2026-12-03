"""
Hospital Appointment Booking Application
Flask Application with Rule-Based Patient Problem Triage & SQLite 3.
"""

import os
import io
import csv
from functools import wraps
from datetime import datetime, date
from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, session, jsonify, Response
)

from database import (
    init_db, verify_admin, get_all_doctors, get_doctor_by_id,
    add_doctor, delete_doctor, toggle_doctor_availability,
    assign_best_doctor_for_department, find_or_create_patient,
    get_all_patients, create_appointment, get_appointment_by_number,
    get_appointments, change_appointment_doctor, update_appointment_status,
    get_appointments_by_patient_phone, get_admin_dashboard_stats
)
from rule_engine import triage_patient, DEPARTMENT_RULES

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "hospital-super-secret-key-2026")


# Ensure DB is initialized before first request
@app.before_request
def initialize_app_db():
    if not hasattr(app, "_db_initialized"):
        init_db()
        app._db_initialized = True


# Context processor for templates
@app.context_processor
def inject_globals():
    return {
        "current_year": datetime.now().year,
        "departments": list(DEPARTMENT_RULES.keys()),
        "admin_logged_in": session.get("admin_logged_in", False),
        "admin_username": session.get("admin_username", "")
    }


def admin_required(f):
    """Decorator to protect admin routes."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("admin_logged_in"):
            flash("Please log in as Admin to access this area.", "warning")
            return redirect(url_for("admin_login", next=request.url))
        return f(*args, **kwargs)
    return decorated_function


# ==========================================
# PATIENT ROUTES
# ==========================================

@app.route("/")
def index():
    """Landing Page with services, featured doctors, and booking CTA."""
    doctors = get_all_doctors(available_only=True)
    return render_template("index.html", doctors=doctors[:6], all_departments=DEPARTMENT_RULES)


@app.route("/book", methods=["GET", "POST"])
def book_appointment():
    """Appointment booking form with rule-based triage and doctor assignment."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        age_str = request.form.get("age", "").strip()
        gender = request.form.get("gender", "").strip()
        phone = request.form.get("phone", "").strip()
        email = request.form.get("email", "").strip()
        address = request.form.get("address", "").strip()
        problem = request.form.get("problem", "").strip()
        appointment_date = request.form.get("appointment_date", "").strip()
        time_slot = request.form.get("time_slot", "").strip()
        selected_symptoms = request.form.getlist("symptoms")

        # Basic Validation
        if not (name and age_str and gender and phone and problem and appointment_date and time_slot):
            flash("Please fill in all required fields.", "danger")
            return redirect(url_for("book_appointment"))

        try:
            age = int(age_str)
        except ValueError:
            flash("Please enter a valid age.", "danger")
            return redirect(url_for("book_appointment"))

        # 1. Apply Rule-Based Triage
        triage_result = triage_patient(
            problem_description=problem,
            patient_age=age,
            selected_symptoms=selected_symptoms
        )
        assigned_dept = triage_result["department"]
        triage_reason = triage_result["explanation"]

        # 2. Select / Assign Doctor based on Department
        assigned_doctor = assign_best_doctor_for_department(assigned_dept)
        if not assigned_doctor:
            flash("No doctor is currently registered in this department. Please contact support.", "danger")
            return redirect(url_for("book_appointment"))

        # 3. Create or Find Patient
        patient = find_or_create_patient(
            name=name, age=age, gender=gender,
            phone=phone, email=email, address=address
        )

        # 4. Create Appointment
        apt_number, apt_id = create_appointment(
            patient_id=patient["id"],
            doctor_id=assigned_doctor["id"],
            department=assigned_dept,
            problem_description=problem,
            triage_reason=triage_reason,
            appointment_date=appointment_date,
            time_slot=time_slot,
            status="Confirmed"
        )

        flash(f"Appointment booked successfully! Segregated to {assigned_dept}.", "success")
        return redirect(url_for("booking_confirmation", appointment_number=apt_number))

    # GET: render form
    today_date = date.today().strftime("%Y-%m-%d")
    return render_template("book.html", today_date=today_date)


@app.route("/api/triage-preview", methods=["POST"])
def api_triage_preview():
    """API endpoint providing real-time triage feedback as patient describes their problem."""
    data = request.get_json() or {}
    problem = data.get("problem", "")
    age = data.get("age")
    symptoms = data.get("symptoms", [])

    if age is not None:
        try:
            age = int(age)
        except (ValueError, TypeError):
            age = None

    triage_result = triage_patient(problem, patient_age=age, selected_symptoms=symptoms)

    # Fetch available doctors in the matched department
    dept = triage_result["department"]
    available_docs = get_all_doctors(department=dept, available_only=True)
    doctors_info = [
        {
            "id": d["id"],
            "name": d["name"],
            "specialization": d["specialization"],
            "qualification": d["qualification"],
            "experience_years": d.get("experience_years", 10),
            "fee": d["fee"],
            "rating": d.get("rating", 4.9),
            "reviews_count": d.get("reviews_count", 128),
            "languages": d.get("languages", "English, Hindi"),
            "room_no": d.get("room_no", "OPD Suite 204")
        } for d in available_docs
    ]

    return jsonify({
        "status": "success",
        "triage": triage_result,
        "available_doctors": doctors_info
    })


@app.route("/confirmation/<appointment_number>")
def booking_confirmation(appointment_number):
    """Display appointment pass / confirmation details."""
    appointment = get_appointment_by_number(appointment_number)
    if not appointment:
        flash("Appointment not found.", "danger")
        return redirect(url_for("index"))

    return render_template("confirmation.html", appointment=appointment)


@app.route("/status", methods=["GET", "POST"])
def check_status():
    """Allow patient to search for their appointments by phone number or appointment ID."""
    appointments = []
    searched = False
    query = ""

    if request.method == "POST":
        query = request.form.get("search_query", "").strip()
        searched = True

        if query.upper().startswith("APT-"):
            apt = get_appointment_by_number(query.upper())
            if apt:
                appointments = [apt]
        else:
            appointments = get_appointments_by_patient_phone(query)

    return render_template("status.html", appointments=appointments, searched=searched, query=query)


# ==========================================
# ADMIN ROUTES
# ==========================================

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    """Admin login page. Credentials: lucky / 123."""
    if session.get("admin_logged_in"):
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if verify_admin(username, password):
            session["admin_logged_in"] = True
            session["admin_username"] = username
            flash("Welcome back, Administrator!", "success")
            next_url = request.args.get("next")
            return redirect(next_url or url_for("admin_dashboard"))
        else:
            flash("Invalid admin username or password.", "danger")

    return render_template("admin/login.html")


@app.route("/admin/logout")
def admin_logout():
    """Clear admin session."""
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("admin_login"))


@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    """Admin analytics and metrics dashboard."""
    stats = get_admin_dashboard_stats()
    return render_template("admin/dashboard.html", stats=stats)


@app.route("/admin/appointments")
@admin_required
def admin_appointments():
    """
    View all appointments with:
    - Sorting by date, patient name, doctor, department, or status
    - Filtering by department, doctor, status, search query
    - Modal action to change doctor
    """
    department = request.args.get("department", "").strip() or None
    doctor_id = request.args.get("doctor_id", "").strip() or None
    status = request.args.get("status", "").strip() or None
    search_q = request.args.get("q", "").strip() or None
    sort_by = request.args.get("sort_by", "appointment_date").strip()
    sort_order = request.args.get("sort_order", "desc").strip()

    if doctor_id:
        try:
            doctor_id = int(doctor_id)
        except ValueError:
            doctor_id = None

    appointments = get_appointments(
        department=department,
        doctor_id=doctor_id,
        status=status,
        search_query=search_q,
        sort_by=sort_by,
        sort_order=sort_order
    )

    all_doctors = get_all_doctors()
    departments = list(DEPARTMENT_RULES.keys())

    return render_template(
        "admin/appointments.html",
        appointments=appointments,
        all_doctors=all_doctors,
        departments=departments,
        selected_dept=department,
        selected_doc=doctor_id,
        selected_status=status,
        search_q=search_q or "",
        sort_by=sort_by,
        sort_order=sort_order
    )


@app.route("/admin/appointments/<int:apt_id>/change-doctor", methods=["POST"])
@admin_required
def admin_change_doctor(apt_id):
    """Admin re-assigns an appointment to another doctor."""
    new_doctor_id = request.form.get("doctor_id")
    try:
        new_doctor_id = int(new_doctor_id)
        success, msg = change_appointment_doctor(apt_id, new_doctor_id)
        if success:
            flash(msg, "success")
        else:
            flash(msg, "danger")
    except (ValueError, TypeError):
        flash("Invalid doctor selection.", "danger")

    return redirect(request.referrer or url_for("admin_appointments"))


@app.route("/admin/appointments/<int:apt_id>/change-status", methods=["POST"])
@admin_required
def admin_change_status(apt_id):
    """Admin updates appointment status (Confirmed, Completed, Cancelled)."""
    new_status = request.form.get("status")
    success, msg = update_appointment_status(apt_id, new_status)
    if success:
        flash(msg, "success")
    else:
        flash(msg, "danger")

    return redirect(request.referrer or url_for("admin_appointments"))


@app.route("/admin/appointments/export-csv")
@admin_required
def admin_export_csv():
    """Download appointment list as CSV file with sorting and filters applied."""
    department = request.args.get("department", "").strip() or None
    doctor_id = request.args.get("doctor_id", "").strip() or None
    status = request.args.get("status", "").strip() or None
    search_q = request.args.get("q", "").strip() or None
    sort_by = request.args.get("sort_by", "appointment_date").strip()
    sort_order = request.args.get("sort_order", "desc").strip()

    if doctor_id:
        try:
            doctor_id = int(doctor_id)
        except ValueError:
            doctor_id = None

    appointments = get_appointments(
        department=department,
        doctor_id=doctor_id,
        status=status,
        search_query=search_q,
        sort_by=sort_by,
        sort_order=sort_order
    )

    output = io.StringIO()
    writer = csv.writer(output)

    # Write CSV Header
    writer.writerow([
        "Appointment No", "Date", "Time Slot", "Status",
        "Patient Name", "Age", "Gender", "Phone", "Email",
        "Department", "Doctor Assigned", "Specialization",
        "Problem Description", "Triage Reason", "Booked At"
    ])

    for a in appointments:
        writer.writerow([
            a.get("appointment_number", ""),
            a.get("appointment_date", ""),
            a.get("time_slot", ""),
            a.get("status", ""),
            a.get("patient_name", ""),
            a.get("patient_age", ""),
            a.get("patient_gender", ""),
            a.get("patient_phone", ""),
            a.get("patient_email", ""),
            a.get("department", ""),
            a.get("doctor_name", ""),
            a.get("doctor_specialization", ""),
            a.get("problem_description", ""),
            a.get("triage_reason", ""),
            a.get("created_at", "")
        ])

    csv_data = output.getvalue()
    output.close()

    filename = f"hospital_appointments_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@app.route("/admin/doctors")
@admin_required
def admin_doctors():
    """List all doctors with availability status and add/remove controls."""
    doctors = get_all_doctors()
    departments = list(DEPARTMENT_RULES.keys())
    return render_template("admin/doctors.html", doctors=doctors, departments=departments)


@app.route("/admin/doctors/add", methods=["POST"])
@admin_required
def admin_add_doctor():
    """Add a new doctor to the hospital registry."""
    name = request.form.get("name", "").strip()
    department = request.form.get("department", "").strip()
    specialization = request.form.get("specialization", "").strip()
    qualification = request.form.get("qualification", "").strip()
    exp_str = request.form.get("experience_years", "0").strip()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip()
    fee_str = request.form.get("fee", "500").strip()
    is_available = 1 if request.form.get("is_available") == "1" else 0

    if not (name and department and specialization and qualification):
        flash("Please fill in all mandatory doctor details.", "danger")
        return redirect(url_for("admin_doctors"))

    try:
        exp_years = int(exp_str)
        fee = float(fee_str)
    except ValueError:
        exp_years = 0
        fee = 500.0

    add_doctor(name, department, specialization, qualification, exp_years, phone, email, fee, is_available)
    flash(f"Doctor {name} added successfully to {department}!", "success")
    return redirect(url_for("admin_doctors"))


@app.route("/admin/doctors/<int:doc_id>/delete", methods=["POST"])
@admin_required
def admin_delete_doctor(doc_id):
    """Remove a doctor if no appointments exist."""
    success, msg = delete_doctor(doc_id)
    if success:
        flash(msg, "success")
    else:
        flash(msg, "warning")
    return redirect(url_for("admin_doctors"))


@app.route("/admin/doctors/<int:doc_id>/toggle-availability", methods=["POST"])
@admin_required
def admin_toggle_availability(doc_id):
    """Toggle doctor availability between Available and Unavailable."""
    new_status = toggle_doctor_availability(doc_id)
    if new_status is not None:
        status_text = "Available" if new_status == 1 else "Unavailable (On Leave)"
        flash(f"Doctor availability updated to: {status_text}.", "success")
    else:
        flash("Doctor not found.", "danger")

    return redirect(request.referrer or url_for("admin_doctors"))


@app.route("/admin/patients")
@admin_required
def admin_patients():
    """View unique patient directory and their total appointment count."""
    patients = get_all_patients()
    return render_template("admin/patients.html", patients=patients)


if __name__ == "__main__":
    init_db()
    print("Starting Hospital Appointment Booking App at http://127.0.0.1:5000")
    print("Admin login: Username = lucky, Password = 123")
    app.run(debug=True, host="127.0.0.1", port=5000)
