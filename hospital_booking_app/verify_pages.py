"""
Quick verification script to test all routes render properly.
"""

from app import app
from database import init_db

init_db()
client = app.test_client()

# 1. Test public pages
pages = [
    ("/", "MediCare"),
    ("/book", "Patient Appointment Booking"),
    ("/status", "Check Appointment Status"),
    ("/confirmation/APT-202609-1001", "Appointment Reference"),
    ("/admin/login", "Hospital Admin Portal")
]

for url, expected_text in pages:
    res = client.get(url)
    assert res.status_code == 200, f"Failed {url} with status {res.status_code}"
    assert expected_text in res.data.decode("utf-8"), f"Missing '{expected_text}' in {url}"
    print(f"PASS: {url}")

# 2. Login admin
res = client.post("/admin/login", data={"username": "lucky", "password": "123"}, follow_redirects=True)
assert "Hospital Administration" in res.data.decode("utf-8")
print("PASS: Admin Login (lucky / 123)")

# 3. Test admin pages
admin_pages = [
    ("/admin/dashboard", "Hospital Administration"),
    ("/admin/appointments", "Hospital Appointments Roster"),
    ("/admin/doctors", "Hospital Medical Staff"),
    ("/admin/patients", "Registered Patients Directory"),
    ("/admin/appointments/export-csv", "Appointment No")
]

for url, expected_text in admin_pages:
    res = client.get(url)
    assert res.status_code == 200, f"Failed {url} with status {res.status_code}"
    assert expected_text in res.data.decode("utf-8"), f"Missing '{expected_text}' in {url}"
    print(f"PASS: {url}")

print("\nALL ROUTES AND ENDPOINTS VERIFIED SUCCESSFULLY!")
