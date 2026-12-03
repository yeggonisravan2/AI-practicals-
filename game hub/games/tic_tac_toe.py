from flask import Blueprint, render_template, request, jsonify
import math

ttt_bp = Blueprint("tic_tac_toe", __name__)

WIN_CONDITIONS = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8],
    [0, 3, 6], [1, 4, 7], [2, 5, 8],
    [0, 4, 8], [2, 4, 6]
]

def check_winner(board):
    for combo in WIN_CONDITIONS:
        if board[combo[0]] and board[combo[0]] == board[combo[1]] == board[combo[2]]:
            return board[combo[0]]
    if "" not in board:
        return "Tie"
    return None

def minimax(board, depth, is_maximizing, ai_symbol, human_symbol, alpha, beta):
    winner = check_winner(board)
    if winner == ai_symbol:
        return 10 - depth
    elif winner == human_symbol:
        return depth - 10
    elif winner == "Tie":
        return 0

    if is_maximizing:
        max_eval = -math.inf
        for i in range(9):
            if board[i] == "":
                board[i] = ai_symbol
                eval_score = minimax(board, depth + 1, False, ai_symbol, human_symbol, alpha, beta)
                board[i] = ""
                max_eval = max(max_eval, eval_score)
                alpha = max(alpha, eval_score)
                if beta <= alpha:
                    break
        return max_eval
    else:
        min_eval = math.inf
        for i in range(9):
            if board[i] == "":
                board[i] = human_symbol
                eval_score = minimax(board, depth + 1, True, ai_symbol, human_symbol, alpha, beta)
                board[i] = ""
                min_eval = min(min_eval, eval_score)
                beta = min(beta, eval_score)
                if beta <= alpha:
                    break
        return min_eval

def get_best_move(board, ai_symbol, human_symbol):
    best_score = -math.inf
    best_move = None
    for i in range(9):
        if board[i] == "":
            board[i] = ai_symbol
            score = minimax(board, 0, False, ai_symbol, human_symbol, -math.inf, math.inf)
            board[i] = ""
            if score > best_score:
                best_score = score
                best_move = i
    return best_move

@ttt_bp.route("/")
def home():
    return render_template("games/tic_tac_toe.html")

@ttt_bp.route("/move", methods=["POST"])
def make_move():
    data = request.get_json(silent=True) or {}
    board = data.get("board", [""] * 9)
    human_symbol = data.get("human_symbol", "X")
    ai_symbol = "O" if human_symbol == "X" else "X"

    winner = check_winner(board)
    if winner:
        return jsonify({"board": board, "winner": winner})

    ai_move = get_best_move(board, ai_symbol, human_symbol)
    if ai_move is not None:
        board[ai_move] = ai_symbol

    winner = check_winner(board)
    return jsonify({"board": board, "ai_move": ai_move, "winner": winner})