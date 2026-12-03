# Contributing to MediCare Hospital Appointment Booking App

Thank you for your interest in contributing to the MediCare Hospital System! We welcome improvements, bug reports, and enhancements.

## Project Structure

- `app.py`: Main Flask application with patient routing, admin management, and REST APIs.
- `rule_engine.py`: Deterministic symptom triage engine mapping clinical conditions to hospital specialties.
- `database.py`: SQLite 3 interface, schema definitions, and seeding routines.
- `templates/`: Jinja2 templates (patient portal and administrative dashboard).
- `static/`: Modern styling and client-side interactions.
- `test_app.py`: Unit and integration test suite.
- `verify_pages.py`: Automated route health check.

## Development Workflow

1. Fork and clone the repository.
2. Install Python 3.10+ dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the development server:
   ```bash
   python app.py
   ```
4. Run tests before submitting a Pull Request:
   ```bash
   python test_app.py
   python verify_pages.py
   ```

## Pull Request Guidelines

- Ensure all 14 tests pass.
- Write clear commit messages (e.g., `feat:`, `fix:`, `docs:`, `style:`).
- Document any new rule mappings or database modifications.
