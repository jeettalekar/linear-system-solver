# Linear System Solver Suite

A small college project in **Linear Algebra** that solves systems of linear
equations (2 or 3 variables) using **Gaussian Elimination**, shows every step,
and stores a calculation history in **SQLite**.

## Features
- Enter coefficients for 2-variable or 3-variable systems
- Displays coefficient matrix, augmented matrix, row operations and final x, y, z
- Detects systems with **no solution** or **infinitely many solutions**
- Validates input (e.g. an all-zero equation)
- History page: view and delete saved records

## Tech Stack
Python, Streamlit, SQLite, NumPy, SymPy

## Project Structure
| File | Purpose |
|------|---------|
| `app.py` | Streamlit user interface |
| `solver.py` | Gaussian Elimination and matrix formatting |
| `database.py` | SQLite history functions |
| `requirements.txt` | Python dependencies |

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## How It Works
1. Build the augmented matrix `[A | b]`.
2. Compare rank(A) and rank([A | b]) to detect no/infinite solutions.
3. Forward elimination with partial pivoting creates an upper-triangular matrix.
4. Back substitution finds z, then y, then x.
5. The result is cross-checked with `numpy.linalg.solve`.

## Sample Test
`2x + y - z = 8`, `-3x - y + 2z = -11`, `-2x + y + 2z = -3`  ->  x = 2, y = 3, z = -1
