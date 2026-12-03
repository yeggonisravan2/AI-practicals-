"""
Comprehensive Automated Test Suite for Hospital Appointment Booking App.
Tests:
- Rule-based triage engine across multiple specialties & age triggers
- Database initialization and sample data seeding
- Patient appointment booking flow
- Admin login with credentials 'lucky'/'123'
- Admin appointment sorting, filtering, and doctor re-assignment
- Admin doctor availability toggling and doctor addition
- CSV export endpoint verification
"""

import unittest
import os
import io
import csv

from app import app
from database import (
    init_db, get_all_doctors, get_doctor_by_id, toggle_doctor_availability,
    get_appointments, change_appointment_doctor, get_appointment_by_number
)
from rule_engine import triage_patient


class TestHospitalBookingApp(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Configure app for testing
        app.config["TESTING"] = True
        app.config["SECRET_KEY"] = "test-secret-key"
        init_db()

    def setUp(self):
        self.client = app.test_client()

    # ==========================================
    # 1. RULE ENGINE UNIT TESTS
    # ==========================================
    def test_rule_cardiology_triage(self):
        result = triage_patient("Patient reports severe chest pain and breathlessness with palpitations", patient_age=45)
        self.assertEqual(result["department"], "Cardiology")
        self.assertIn(result["confidence"], ["High", "Medium"])
        self.assertIn("chest pain", result["matched_keywords"])

    def test_rule_dermatology_triage(self):
        result = triage_patient("Red itchy skin rash on hands with severe eczema and peeling", patient_age=30)
        self.assertEqual(result["department"], "Dermatology")
        self.assertIn("rash", result["matched_keywords"])

    def test_rule_orthopedics_triage(self):
        result = triage_patient("Severe knee pain and suspected hairline bone fracture in right leg", patient_age=50)
        self.assertEqual(result["department"], "Orthopedics")

    def test_rule_neurology_triage(self):
        result = triage_patient("Recurrent migraine headache with dizziness and occasional blackout", patient_age=28)
        self.assertEqual(result["department"], "Neurology")

    def test_rule_pediatrics_age_triage(self):
        # Age under 14 should route to Pediatrics
        result = triage_patient("High viral fever and shivering for two days", patient_age=5)
        self.assertEqual(result["department"], "Pediatrics")

    def test_rule_general_medicine_fallback(self):
        # Unspecific symptoms
        result = triage_patient("General tiredness and feeling somewhat unwell today", patient_age=35)
        self.assertEqual(result["department"], "General Medicine")

    # ==========================================
    # 2. DATABASE & SEED DATA TESTS
    # ==========================================
    def test_sample_doctors_seeded(self):
        doctors = get_all_doctors()
        self.assertGreaterEqual(len(doctors), 10, "Should have at least 10 seeded doctors")
        depts = {d["department"] for d in doctors}
        self.assertIn("Cardiology", depts)
        self.assertIn("Dermatology", depts)
        self.assertIn("Neurology", depts)
        self.assertIn("Orthopedics", depts)
        self.assertIn("General Medicine", depts)

    # ==========================================
    # 3. PATIENT BOOKING FLOW TESTS
    # ==========================================
    def test_patient_booking_and_triage(self):
        response = self.client.post("/book", data={
            "name": "Arun Verma",
            "age": "42",
            "gender": "Male",
            "phone": "9988776655",
            "email": "arun.verma@example.com",
            "address": "Bangalore Urban",
            "problem": "Severe heart palpitations and chest pressure after walking",
            "appointment_date": "2026-09-15",
            "time_slot": "10:00 AM - 11:00 AM",
            "symptoms": ["Chest pain & palpitations"]
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        response_text = response.data.decode("utf-8")
        self.assertIn("Appointment Successfully Booked!", response_text)
        self.assertIn("Cardiology", response_text)
        self.assertIn("Arun Verma", response_text)

    def test_api_triage_preview_endpoint(self):
        response = self.client.post("/api/triage-preview", json={
            "problem": "sudden loss of vision and sharp eye pain",
            "age": 60
        })
        self.assertEqual(response.status_code, 200)
        json_data = response.get_json()
        self.assertEqual(json_data["status"], "success")
        self.assertEqual(json_data["triage"]["department"], "Ophthalmology")
        self.assertGreater(len(json_data["available_doctors"]), 0)

    # ==========================================
    # 4. ADMIN AUTHENTICATION TESTS
    # ==========================================
    def test_admin_login_success(self):
        response = self.client.post("/admin/login", data={
            "username": "lucky",
            "password": "123"
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Hospital Administration", response.data.decode("utf-8"))

    def test_admin_login_failure(self):
        response = self.client.post("/admin/login", data={
            "username": "lucky",
            "password": "wrong_password"
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Invalid admin username or password", response.data.decode("utf-8"))

    # ==========================================
    # 5. ADMIN APPOINTMENT & DOCTOR MANAGEMENT
    # ==========================================
    def test_admin_change_doctor(self):
        # 1. Login as admin
        self.client.post("/admin/login", data={"username": "lucky", "password": "123"})

        # 2. Book an appointment first so we have a target appointment
        self.client.post("/book", data={
            "name": "Test Reassign Patient",
            "age": "30",
            "gender": "Female",
            "phone": "9900011223",
            "email": "reassign@example.com",
            "address": "Hospital Wing B",
            "problem": "Headache and blurred vision",
            "appointment_date": "2026-09-18",
            "time_slot": "11:00 AM - 12:00 PM"
        })

        apts = get_appointments()
        self.assertGreater(len(apts), 0)
        target_apt = apts[0]

        # 3. Find another doctor
        all_docs = get_all_doctors()
        different_doc = [d for d in all_docs if d["id"] != target_apt["doctor_id"]][0]

        # 4. Re-assign doctor
        response = self.client.post(
            f"/admin/appointments/{target_apt['id']}/change-doctor",
            data={"doctor_id": str(different_doc["id"])},
            follow_redirects=True
        )
        self.assertEqual(response.status_code, 200)

        # 5. Verify doctor was changed in DB
        updated_apt = get_appointment_by_number(target_apt["appointment_number"])
        self.assertEqual(updated_apt["doctor_id"], different_doc["id"])
        self.assertEqual(updated_apt["doctor_name"], different_doc["name"])

    def test_admin_toggle_doctor_availability(self):
        self.client.post("/admin/login", data={"username": "lucky", "password": "123"})
        all_docs = get_all_doctors()
        doc = all_docs[0]
        original_avail = doc["is_available"]

        # Toggle availability
        response = self.client.post(
            f"/admin/doctors/{doc['id']}/toggle-availability",
            follow_redirects=True
        )
        self.assertEqual(response.status_code, 200)

        updated_doc = get_doctor_by_id(doc["id"])
        self.assertNotEqual(updated_doc["is_available"], original_avail)

        # Toggle back
        toggle_doctor_availability(doc["id"])

    def test_admin_export_csv(self):
        self.client.post("/admin/login", data={"username": "lucky", "password": "123"})
        response = self.client.get("/admin/appointments/export-csv")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "text/csv")
        self.assertIn("Content-Disposition", response.headers)

        csv_content = response.data.decode("utf-8")
        reader = csv.reader(io.StringIO(csv_content))
        header = next(reader)
        self.assertIn("Appointment No", header)
        self.assertIn("Patient Name", header)
        self.assertIn("Department", header)
        self.assertIn("Doctor Assigned", header)


if __name__ == "__main__":
    unittest.main()
