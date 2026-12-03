import random
from flask import Flask, jsonify, render_template, request
from mdp import IrrigationMDP

app = Flask(__name__, template_folder="template")
mdp = IrrigationMDP()


def create_initial_farm():
    """Creates a 3x3 virtual farm starting mostly dry to demonstrate MDP recovery."""
    initial_moistures = [15, 28, 12, 35, 18, 48, 22, 10, 30]
    return [
        {
            "id": i,
            "moisture": float(m),
            "state": mdp.STATES[mdp.moisture_to_state(m)],
            "action": "WAIT",
            "is_watering": False,
        }
        for i, m in enumerate(initial_moistures)
    ]


farm_state = {
    "plots": create_initial_farm(),
    "tick": 0,
    "total_waterings": 0,
    "auto_mdp": True,
}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/state", methods=["GET"])
def get_state():
    return jsonify({
        "plots": farm_state["plots"],
        "tick": farm_state["tick"],
        "total_waterings": farm_state["total_waterings"],
        "mdp_table": mdp.summary(),
    })


@app.route("/api/step", methods=["POST"])
def step_simulation():
    data = request.get_json(silent=True) or {}
    use_mdp = data.get("use_mdp", True)
    heatwave = data.get("heatwave", False)

    farm_state["tick"] += 1

    for plot in farm_state["plots"]:
        # 1. Measure current soil moisture & query MDP
        _, action = mdp.choose_action(plot["moisture"])
        if not use_mdp:
            action = "WAIT"

        plot["action"] = action
        plot["is_watering"] = action == "WATER"

        # 2. Apply evaporation (stronger during a heatwave)
        evaporation = random.uniform(6.0, 12.0) if heatwave else random.uniform(3.0, 7.5)
        moisture = plot["moisture"] - evaporation

        # 3. Apply watering if MDP decided to WATER
        if plot["is_watering"]:
            moisture += random.uniform(22.0, 32.0)
            farm_state["total_waterings"] += 1

        # 4. Clamp between 0 and 100 and update state label
        moisture = max(0.0, min(100.0, moisture))
        plot["moisture"] = round(moisture, 1)
        plot["state"] = mdp.STATES[mdp.moisture_to_state(moisture)]

    return get_state()


@app.route("/api/drought", methods=["POST"])
def trigger_drought():
    """Simulates a sudden dry spell to test MDP responsiveness."""
    for plot in farm_state["plots"]:
        plot["moisture"] = round(max(0.0, plot["moisture"] - random.uniform(25.0, 40.0)), 1)
        plot["state"] = mdp.STATES[mdp.moisture_to_state(plot["moisture"])]
        plot["is_watering"] = False
        plot["action"] = "WAIT"
    return get_state()


@app.route("/api/water/<int:plot_id>", methods=["POST"])
def manual_water(plot_id):
    """Allows manually watering a single plot to observe state changes."""
    if 0 <= plot_id < len(farm_state["plots"]):
        plot = farm_state["plots"][plot_id]
        plot["moisture"] = round(min(100.0, plot["moisture"] + 25.0), 1)
        plot["state"] = mdp.STATES[mdp.moisture_to_state(plot["moisture"])]
        plot["is_watering"] = True
        plot["action"] = "WATER"
        farm_state["total_waterings"] += 1
    return get_state()


@app.route("/api/reset", methods=["POST"])
def reset_farm():
    farm_state["plots"] = create_initial_farm()
    farm_state["tick"] = 0
    farm_state["total_waterings"] = 0
    return get_state()


if __name__ == "__main__":
    app.run(debug=True)