from flask import Blueprint, render_template, request, jsonify
import random

snl_bp = Blueprint("snake_ladder", __name__)

BOARD_SIZE = 100
DEFAULT_SNAKES = {16: 6, 47: 26, 49: 11, 56: 53, 62: 19, 64: 60, 87: 24, 93: 73, 95: 75, 98: 78}
DEFAULT_LADDERS = {1: 38, 4: 14, 9: 31, 21: 42, 28: 84, 36: 44, 51: 67, 71: 91, 80: 100}
STANDARD_DICE = [1, 2, 3, 4, 5, 6]

current_snakes = dict(DEFAULT_SNAKES)
current_ladders = dict(DEFAULT_LADDERS)

def mutate_random_elements():
    global current_snakes, current_ladders
    event_msg = None
    if random.random() < 0.25:
        occupied = set(current_snakes.keys()) | set(current_ladders.keys())
        event_type = random.choice(["shift_ladder", "shift_snake"])
        if event_type == "shift_ladder":
            base = random.randint(15, 65)
            if base not in occupied:
                top = min(99, base + random.randint(15, 30))
                current_ladders[base] = top
                event_msg = f"Spatial Shift: A new ladder appeared at {base} -> {top}!"
        elif event_type == "shift_snake":
            head = random.randint(30, 95)
            if head not in occupied:
                tail = max(2, head - random.randint(15, 35))
                current_snakes[head] = tail
                event_msg = f"Chaos Surge: A wandering snake nested at {head} -> {tail}!"
    return event_msg

def calculate_random_win_odds(p1_pos, p2_pos):
    raw_p1 = max(5, (p1_pos + 1) + random.randint(-15, 15))
    raw_p2 = max(5, (p2_pos + 1) + random.randint(-15, 15))
    total = raw_p1 + raw_p2
    p1_chance = round((raw_p1 / total) * 100)
    return p1_chance, 100 - p1_chance

def simulate_step(pos, roll):
    new_pos = pos + roll
    if new_pos > BOARD_SIZE:
        new_pos = pos
    event = None
    if new_pos in current_snakes:
        new_pos = current_snakes[new_pos]
        event = "snake"
    elif new_pos in current_ladders:
        new_pos = current_ladders[new_pos]
        event = "ladder"
    return new_pos, event

@snl_bp.route("/")
def home():
    global current_snakes, current_ladders
    current_snakes = dict(DEFAULT_SNAKES)
    current_ladders = dict(DEFAULT_LADDERS)
    return render_template("games/snake_ladder.html", snakes=current_snakes, ladders=current_ladders)

@snl_bp.route("/roll", methods=["POST"])
def roll():
    data = request.get_json(silent=True) or {}
    p1_pos = data.get("p1_pos", 0)
    p2_pos = data.get("p2_pos", 0)
    roller = data.get("roller", "p1")

    board_event = mutate_random_elements()
    roll_val = random.choice(STANDARD_DICE)

    active_pos = p1_pos if roller == "p1" else p2_pos
    new_pos, event = simulate_step(active_pos, roll_val)

    if roller == "p1":
        p1_pos = new_pos
        winner = "Player 1" if new_pos >= BOARD_SIZE else None
    elif roller == "p2":
        p2_pos = new_pos
        winner = "Player 2" if new_pos >= BOARD_SIZE else None
    else:
        p2_pos = new_pos
        winner = "AI" if new_pos >= BOARD_SIZE else None

    p1_chance, p2_chance = calculate_random_win_odds(p1_pos, p2_pos)

    return jsonify({
        "roller": roller,
        "roll": roll_val,
        "new_pos": new_pos,
        "p1_pos": p1_pos,
        "p2_pos": p2_pos,
        "event": event,
        "board_event": board_event,
        "snakes": current_snakes,
        "ladders": current_ladders,
        "winner": winner,
        "extra_turn": (roll_val == 6 and not winner),
        "player_chance": p1_chance,
        "ai_chance": p2_chance
    })