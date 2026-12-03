from flask import Blueprint, render_template, request, jsonify
import random
import copy

ludo_bp = Blueprint("ludo", __name__)

COLOR_OFFSETS = {
    "red": 0,
    "green": 13,
    "yellow": 26,
    "blue": 39
}

SAFE_TILES = {0, 8, 13, 21, 26, 34, 39, 47}
ALL_COLORS = ["red", "green", "yellow", "blue"]


def step_piece(current_step, roll):
    if current_step == -1:
        return 0 if roll == 6 else -1
    if current_step + roll > 57:
        return current_step
    return current_step + roll


def get_board_pos(color, step):
    if step == -1:
        return -1
    if step >= 52:
        return 100 + step
    return (step + COLOR_OFFSETS[color]) % 52


def get_legal_moves(color, pieces, roll):
    legal = []
    for idx, step in enumerate(pieces[color]):
        if step == 57:
            continue
        if step == -1 and roll == 6:
            legal.append(idx)
        elif step != -1 and (step + roll) <= 57:
            legal.append(idx)
    return legal


def evaluate_ludo_state(target_color, pieces, active_players):
    score = 0
    for step in pieces[target_color]:
        if step == 57:
            score += 1500
        elif step >= 52:
            score += 300 + (step * 10)
        elif step != -1:
            score += step * 6
            pos = get_board_pos(target_color, step)
            if pos in SAFE_TILES:
                score += 35
        else:
            score -= 40

    for opp_color in active_players:
        if opp_color == target_color:
            continue
        for step in pieces[opp_color]:
            if step == 57:
                score -= 1000
            elif step >= 52:
                score -= 200 + (step * 6)
            elif step != -1:
                score -= step * 3
    return score


def apply_move(pieces, color, token_idx, roll, active_players):
    new_pieces = copy.deepcopy(pieces)
    cur_step = new_pieces[color][token_idx]
    next_step = step_piece(cur_step, roll)
    new_pieces[color][token_idx] = next_step

    captured = False
    if 0 <= next_step < 52:
        my_pos = get_board_pos(color, next_step)
        if my_pos not in SAFE_TILES:
            for opp_color in active_players:
                if opp_color == color:
                    continue
                for opp_idx, opp_step in enumerate(new_pieces[opp_color]):
                    if 0 <= opp_step < 52:
                        opp_pos = get_board_pos(opp_color, opp_step)
                        if my_pos == opp_pos:
                            new_pieces[opp_color][opp_idx] = -1
                            captured = True
    return new_pieces, captured


def get_best_ai_move(color, pieces, roll, active_players):
    moves = get_legal_moves(color, pieces, roll)
    if not moves:
        return None
    if len(moves) == 1:
        return moves[0]

    best_score = -float('inf')
    best_move = moves[0]

    for idx in moves:
        next_state, captured = apply_move(pieces, color, idx, roll, active_players)
        score = evaluate_ludo_state(color, next_state, active_players) + (450 if captured else 0)

        prob = 1.0 / 6.0
        expected_future = 0
        cur_idx = active_players.index(color)
        next_opp = active_players[(cur_idx + 1) % len(active_players)]

        for test_roll in range(1, 7):
            opp_moves = get_legal_moves(next_opp, next_state, test_roll)
            if opp_moves:
                worst_eval = float('inf')
                for om in opp_moves:
                    opp_next, _ = apply_move(next_state, next_opp, om, test_roll, active_players)
                    val = evaluate_ludo_state(color, opp_next, active_players)
                    worst_eval = min(worst_eval, val)
                expected_future += prob * worst_eval
            else:
                expected_future += prob * evaluate_ludo_state(color, next_state, active_players)

        total_score = score + expected_future
        if total_score > best_score:
            best_score = total_score
            best_move = idx

    return best_move


@ludo_bp.route("/")
def home():
    return render_template("games/ludo.html")


@ludo_bp.route("/move", methods=["POST"])
def make_move():
    data = request.get_json(silent=True) or {}
    active_players = data.get("active_players", ALL_COLORS)
    pieces = data.get("pieces", {c: [-1, -1, -1, -1] for c in active_players})
    player = data.get("player", active_players[0])
    mode = data.get("mode", "ai")
    token_idx = data.get("token_idx")
    roll_val = data.get("roll")

    if roll_val is None:
        roll_val = random.randint(1, 6)

    # Human Move (Red in AI mode, or any player in Local PvP)
    if mode == "pvp" or player == "red":
        if token_idx is not None:
            pieces, captured = apply_move(pieces, player, token_idx, roll_val, active_players)
            winner = player.capitalize() if all(p == 57 for p in pieces[player]) else None
            extra_turn = (roll_val == 6 or captured) and not winner
            return jsonify({
                "pieces": pieces,
                "roll": roll_val,
                "winner": winner,
                "extra_turn": extra_turn,
                "captured": captured
            })
        else:
            legal = get_legal_moves(player, pieces, roll_val)
            return jsonify({"roll": roll_val, "legal_moves": legal})

    # AI Turn
    else:
        ai_move = get_best_ai_move(player, pieces, roll_val, active_players)
        captured = False
        if ai_move is not None:
            pieces, captured = apply_move(pieces, player, ai_move, roll_val, active_players)

        winner = f"{player.capitalize()} (AI)" if all(p == 57 for p in pieces[player]) else None
        extra_turn = (roll_val == 6 or captured) and not winner

        return jsonify({
            "pieces": pieces,
            "roll": roll_val,
            "ai_move": ai_move,
            "winner": winner,
            "extra_turn": extra_turn,
            "captured": captured
        })