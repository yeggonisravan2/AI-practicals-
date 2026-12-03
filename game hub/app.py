from flask import Flask, render_template
from games.car_racing import race_bp
from games.ludo import ludo_bp
from games.snake_ladder import snl_bp
from games.tic_tac_toe import ttt_bp

app = Flask(__name__)

# Register all 4 modular game blueprints
app.register_blueprint(ttt_bp, url_prefix="/game/tic-tac-toe")
app.register_blueprint(snl_bp, url_prefix="/game/snake-ladder")
app.register_blueprint(ludo_bp, url_prefix="/game/ludo")
app.register_blueprint(race_bp, url_prefix="/game/car-racing")

@app.route("/")
def dashboard():
    return render_template("dashboard.html")

if __name__ == "__main__":
    app.run(debug=True, port=5000)