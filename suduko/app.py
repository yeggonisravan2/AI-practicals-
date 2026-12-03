import logging
from typing import List, Set, Tuple, Optional
from flask import Flask, render_template, request, jsonify

# Configure basic logging for production visibility
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)

class RuleBasedSudoku:
    """A Constraint Propagation Sudoku solver using Naked and Hidden Singles."""
    
    def __init__(self):
        self.grid: List[List[Set[int]]] = [[set(range(1, 10)) for _ in range(9)] for _ in range(9)]

    def load_puzzle(self, puzzle_matrix: List[List[int]]) -> bool:
        """Loads a puzzle and triggers initial constraint propagation."""
        for r in range(9):
            for c in range(9):
                val = puzzle_matrix[r][c]
                if val != 0:
                    if not self.assign(r, c, val):
                        return False
        return True

    def assign(self, r: int, c: int, val: int) -> bool:
        """Assigns a value by aggressively eliminating all other possibilities."""
        other_values = self.grid[r][c].copy()
        other_values.discard(val)
        
        for other_val in other_values:
            if not self.eliminate(r, c, other_val):
                return False
        return True

    def eliminate(self, r: int, c: int, val: int) -> bool:
        """Core Engine: Eliminates possibilities and cascades singletons."""
        if val not in self.grid[r][c]:
            return True
        
        self.grid[r][c].remove(val)
        
        if len(self.grid[r][c]) == 0:
            return False # Contradiction detected
            
        # RULE 1: Naked Single (If only one possibility remains, eliminate it from peers)
        if len(self.grid[r][c]) == 1:
            remaining_val = list(self.grid[r][c])[0]
            for pr, pc in self._get_peers(r, c):
                if not self.eliminate(pr, pc, remaining_val):
                    return False
                    
        # RULE 2: Hidden Single (If a unit has only one spot left for a value, assign it)
        for unit in self._get_units(r, c):
            places = [(ur, uc) for ur, uc in unit if val in self.grid[ur][uc]]
            if len(places) == 0:
                return False
            if len(places) == 1:
                ur, uc = places[0]
                if not self.assign(ur, uc, val):
                    return False
                    
        return True

    def _get_peers(self, r: int, c: int) -> Set[Tuple[int, int]]:
        peers = set()
        for i in range(9):
            if i != c: peers.add((r, i))
            if i != r: peers.add((i, c))
            
        box_r, box_c = (r // 3) * 3, (c // 3) * 3
        for i in range(3):
            for j in range(3):
                if (box_r + i, box_c + j) != (r, c):
                    peers.add((box_r + i, box_c + j))
        return peers

    def _get_units(self, r: int, c: int) -> List[List[Tuple[int, int]]]:
        row_unit = [(r, i) for i in range(9)]
        col_unit = [(i, c) for i in range(9)]
        box_r, box_c = (r // 3) * 3, (c // 3) * 3
        box_unit = [(box_r + i, box_c + j) for i in range(3) for j in range(3)]
        return [row_unit, col_unit, box_unit]

    def is_fully_solved(self) -> bool:
        return all(len(self.grid[r][c]) == 1 for r in range(9) for c in range(9))

    def export_grid(self) -> List[List[int]]:
        """Returns the grid state, using 0 for unresolved cells."""
        return [[list(self.grid[r][c])[0] if len(self.grid[r][c]) == 1 else 0 
                 for c in range(9)] for r in range(9)]


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/solve', methods=['POST'])
def solve():
    try:
        data = request.get_json()
        if not data or 'grid' not in data:
            return jsonify({"error": "Malformed request, 'grid' is required."}), 400
            
        puzzle = data['grid']
        if len(puzzle) != 9 or any(len(row) != 9 for row in puzzle):
            return jsonify({"error": "Grid must be exactly 9x9."}), 400

        solver = RuleBasedSudoku()
        success = solver.load_puzzle(puzzle)
        
        if not success:
            return jsonify({"status": "invalid", "message": "Puzzle is mathematically contradictory."}), 422
            
        result_grid = solver.export_grid()
        status = "solved" if solver.is_fully_solved() else "partial"
        message = "Solved successfully!" if status == "solved" else "Partially solved (requires advanced techniques)."
        
        return jsonify({
            "status": status,
            "message": message,
            "grid": result_grid
        }), 200

    except Exception as e:
        logger.error(f"Server error: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)