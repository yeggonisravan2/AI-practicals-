# Express Coach — Bus Seat Booking System

A lightweight, rule-based bus seat reservation web application built with **Python (Flask)** and a responsive, zero-dependency **HTML/CSS/JavaScript** frontend.

## Features

- **Realistic 2+2 Coach Layout:** Visualizes a 20-seat AC seater cabin complete with driver cockpit, entry indicator, aisle corridor, and top-down seat silhouettes.
- **Two-Step Seat Selection:** Select one or more available seats, review row numbers and positions (Window vs. Aisle) in the summary panel, and confirm in a single action.
- **Rule-Based Booking Engine:**
  - **Rule 1 (Vacant):** Marks the requested seat as `booked` and returns HTTP `200`.
  - **Rule 2 (Already Booked):** Rejects duplicate bookings and returns HTTP `400` to prevent double-booking.
- **Live Availability Tracking:** Automatically updates total, available, and booked seat counts in real time.
- **Non-Blocking Feedback:** Displays toast notifications for successful reservations, booking conflicts, and network errors.

## Tech Stack

- **Backend:** Python 3, Flask
- **Frontend:** HTML5 (Jinja2), CSS3, Vanilla JavaScript (Fetch API)

## Project Structure

```text
.
├── main.py
└── templates/
    └── index.html
```

## Getting Started

### Prerequisites

- Python 3.8 or higher
- `pip` package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone [https://github.com/](https://github.com/)<your-username>/<your-repo-name>.git
   cd <your-repo-name>
   ```

2. **Install Flask**
   ```bash
   pip install flask
   ```

3. **Run the application**
   ```bash
   python main.py
   ```

4. **Open in your browser**
   ```text
   [http://127.0.0.1:5000](http://127.0.0.1:5000)
   ```

## API Reference

### `GET /`
Renders the seat booking interface (`templates/index.html`) initialized with the current seat state dictionary.

### `POST /book`
Attempts to book a single seat by ID.

**Request Body**
```json
{
  "seat_id": 5
}
```

**Success Response (`200 OK`)**
```json
{
  "status": "success",
  "message": "Seat 5 successfully booked!"
}
```

**Conflict Response (`400 Bad Request`)**
```json
{
  "status": "error",
  "message": "Sorry, this seat was just booked by someone else."
}
```

## Notes

- Seat states are stored in memory inside `main.py` (`total_seats = 20`), so restarting the Flask server resets all seats to `vacant`.
- To customize capacity, update `total_seats` in `main.py`.

## License

This project is open source and available under the [MIT License](LICENSE).