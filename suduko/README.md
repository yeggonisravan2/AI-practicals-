# Sudoku Solver — Rule-Based Constraint Propagation Engine

A full-stack Sudoku solver built with **Python (Flask)** and vanilla **HTML/CSS/JavaScript**. Instead of relying on brute-force guessing or machine learning, the backend solves puzzles deterministically using **Rule-Based Programming** and **Constraint Propagation**.

---

## Features

- **Rule-Based Deduction Engine**: Solves puzzles using pure logical inference (Naked Singles and Hidden Singles).
- **Real-Time Validation**: Highlights row, column, and 3x3 subgrid conflicts as you type.
- **Interactive Board**: Highlights active peers and matching digits, distinguishes user clues from solved cells, and supports full keyboard navigation plus an on-screen keypad.
- **Built-in Sample Puzzles**: Includes Easy, Medium, and Hard presets to test both complete and partial deduction.
- **REST API**: Clean JSON endpoint (`POST /api/solve`) for solving any 9x9 Sudoku matrix.

---

## What Is Rule-Based Programming?

**Rule-Based Programming** is a classic paradigm of **Symbolic AI** where a system makes decisions by applying an explicit set of human-readable logical rules (*if–then* statements) to a knowledge base.

Unlike machine learning models (which learn statistical patterns from data) or brute-force search algorithms (which try guesses and backtrack on failure), a rule-based system is:

- **Deterministic**: The same input always produces the exact same output.
- **Transparent**: Every decision can be traced directly to a specific rule.
- **Fast**: No training phase and no exponential search tree on logically solvable puzzles.

### How It Works in This Solver

Sudoku is modeled as a **Constraint Satisfaction Problem (CSP)**. In `RuleBasedSudoku`, every cell in the 9x9 grid starts with the full set of candidate digits `{1, 2, 3, 4, 5, 6, 7, 8, 9}`.

When a clue is assigned to a cell, the engine eliminates all other candidates from that cell and triggers a recursive chain reaction (**Constraint Propagation**) using two core rules:

1. **Rule 1 — Naked Single (Elimination)**
   - **Condition**: A cell is reduced to a single remaining candidate.
   - **Action**: Eliminate that digit from all 20 of its peers (the rest of its row, column, and 3x3 box).

2. **Rule 2 — Hidden Single (Unit Deduction)**
   - **Condition**: Within any unit (a row, column, or 3x3 box), a digit has only one remaining valid cell where it can be placed.
   - **Action**: Immediately assign that digit to that cell, triggering further eliminations.

3. **Contradiction Detection**
   - If any cell ends up with `0` valid candidates—or a unit has no valid placement for a digit—the engine halts and flags the puzzle as mathematically contradictory (`HTTP 422`).

### Limitations of Pure Propagation

Because this engine intentionally uses only Naked Singles and Hidden Singles without backtracking search (DFS), it solves easy and many medium puzzles completely. On harder puzzles that require advanced techniques (such as Naked Pairs, X-Wing, or speculative branching), the engine fills in every logically guaranteed cell and returns a `"partial"` status.

---

## Project Structure

```text
.
├── app.py                # Flask server & RuleBasedSudoku constraint propagation engine
└── templates/
    └── index.html        # Interactive frontend UI
```

---

## Getting Started

### Prerequisites

- Python 3.8+
- Flask

### Installation & Running

1. **Clone the repository**
   ```bash
   git clone [https://github.com/your-username/your-repo-name.git](https://github.com/your-username/your-repo-name.git)
   cd your-repo-name
   ```

2. **Install dependencies**
   ```bash
   pip install flask
   ```

3. **Start the Flask server**
   ```bash
   python app.py
   ```

4. **Open in your browser**
   Navigate to `http://localhost:5000`.

---

## API Reference

### `POST /api/solve`

Accepts a 9x9 integer matrix where `0` represents an empty cell.

**Request Body**
```json
{
  "grid": [
    [5, 3, 0, 0, 7, 0, 0, 0, 0],
    [6, 0, 0, 1, 9, 5, 0, 0, 0],
    [0, 9, 8, 0, 0, 0, 0, 6, 0],
    [8, 0, 0, 0, 6, 0, 0, 0, 3],
    [4, 0, 0, 8, 0, 3, 0, 0, 1],
    [7, 0, 0, 0, 2, 0, 0, 0, 6],
    [0, 6, 0, 0, 0, 0, 2, 8, 0],
    [0, 0, 0, 4, 1, 9, 0, 0, 5],
    [0, 0, 0, 0, 8, 0, 0, 7, 9]
  ]
}
```

**Success Response (`200 OK`)**
```json
{
  "status": "solved",
  "message": "Solved successfully!",
  "grid": [[5, 3, 4, 6, 7, 8, 9, 1, 2], "..."]
}
```

**Status Codes**

| Code | Meaning |
| :--- | :--- |
| `200` | Puzzle fully (`"solved"`) or partially (`"partial"`) deduced. |
| `400` | Malformed payload or grid is not 9x9. |
| `422` | Puzzle violates Sudoku constraints (contradiction detected). |
| `500` | Unexpected server error. |

---

## License

MIT