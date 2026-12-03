from flask import Blueprint, render_template, request, jsonify
import random

race_bp = Blueprint('race', __name__)

TRAFFIC_MODELS = [
    {"type": "sports_car", "color": "#dc2626", "length": 62, "width": 34, "speed_mod": 1.2},
    {"type": "suv", "color": "#475569", "length": 70, "width": 36, "speed_mod": 0.8},
    {"type": "sedan", "color": "#0284c7", "length": 60, "width": 33, "speed_mod": 1.0},
    {"type": "taxi", "color": "#eab308", "length": 58, "width": 33, "speed_mod": 0.9}
]

@race_bp.route("/")
def home():
    return render_template("games/car_racing.html")

@race_bp.route("/spawn_hazards", methods=["POST"])
def spawn_hazards():
    data = request.json
    current_y = data.get("current_y", 0)
    hazards = []
    lanes = [0, 1, 2]
    
    for i in range(5):
        offset = current_y + 600 + (i * 240) + random.randint(-40, 40)
        lane = random.choice(lanes)
        item_category = random.choices(["traffic", "nitro", "oil", "gold"], weights=[60, 15, 12, 13])[0]
        
        if item_category == "traffic":
            model = random.choice(TRAFFIC_MODELS)
            hazards.append({
                "y": offset, "lane": lane, "type": "traffic",
                "model": model["type"], "color": model["color"],
                "length": model["length"], "width": model["width"],
                "speed_mod": model["speed_mod"]
            })
        else:
            hazards.append({"y": offset, "lane": lane, "type": item_category})
        
    return jsonify({"hazards": hazards})