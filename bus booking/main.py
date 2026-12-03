from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Rule base initialization: 20 seats (all vacant initially)
total_seats = 20
seats = {i: "vacant" for i in range(1, total_seats + 1)}

@app.route('/')
def index():
    return render_template('index.html', seats=seats)

@app.route('/book', methods=['POST'])
def book_seat():
    seat_id = int(request.json.get('seat_id'))
    
    # Rule 1: If vacant, book it
    if seats.get(seat_id) == "vacant":
        seats[seat_id] = "booked"
        return jsonify({"status": "success", "message": f"Seat {seat_id} successfully booked!"})
    
    # Rule 2: If booked, reject
    return jsonify({"status": "error", "message": "Sorry, this seat was just booked by someone else."}), 400

if __name__ == '__main__':
    app.run(debug=True)