"""
solver.py
Linear algebra logic: Gaussian Elimination with step-by-step output.
Libraries: NumPy (calculations) and SymPy (pretty matrix display).
"""

import numpy as np
import sympy as sp

VARIABLES = ["x", "y", "z"]
TOLERANCE = 1e-9  # values smaller than this are treated as zero


def format_equation(row, variables):
    """Turn [2, -1, 5] into the text '2x - 1y = 5'."""
    n = len(variables)
    text = ""
    for i in range(n):
        coef = row[i]
        if abs(coef) < TOLERANCE:
            continue  # skip zero terms
        sign = "-" if coef < 0 else "+"
        term = f"{abs(coef):g}{variables[i]}"
        if text == "":
            text = f"-{term}" if coef < 0 else term
        else:
            text += f" {sign} {term}"
    if text == "":
        text = "0"
    return f"{text} = {row[n]:g}"


def matrix_to_latex(matrix, augmented=False):
    """Convert a NumPy matrix to LaTeX (fractions where possible) for st.latex."""
    rows = []
    for r in matrix:
        rows.append([sp.nsimplify(round(float(v), 6), rational=True) for v in r])
    m = sp.Matrix(rows)
    latex = sp.latex(m)
    if augmented:
        # Put a vertical bar before the last column
        cols = m.shape[1]
        latex = latex.replace("\\left[\\begin{matrix}", "\\left[\\begin{array}{" + "c" * (cols - 1) + "|c}")
        latex = latex.replace("\\end{matrix}\\right]", "\\end{array}\\right]")
    return latex


def solve_system(A, b):
    """
    Solve A.x = b using Gaussian Elimination with partial pivoting.

    Returns a dictionary with:
      status   : 'unique', 'none' or 'infinite'
      solution : list of values (only when status == 'unique')
      steps    : list of (description, matrix) pairs
      message  : short explanation
    """
    A = np.array(A, dtype=float)
    b = np.array(b, dtype=float)
    n = len(b)

    # Augmented matrix [A | b]
    aug = np.hstack((A, b.reshape(-1, 1)))
    steps = [("Augmented matrix [A | b]", aug.copy())]

    # Check the ranks first to detect "no solution" / "infinite solutions"
    rank_a = np.linalg.matrix_rank(A)
    rank_aug = np.linalg.matrix_rank(aug)
    if rank_a < n:
        if rank_aug > rank_a:
            return {"status": "none", "solution": None, "steps": steps,
                    "message": "The system is inconsistent: it has NO solution."}
        return {"status": "infinite", "solution": None, "steps": steps,
                "message": "The equations are dependent: there are INFINITELY many solutions."}

    # Forward elimination (make zeros below the diagonal)
    for col in range(n):
        # Partial pivoting: pick the row with the largest value in this column
        pivot_row = col + np.argmax(np.abs(aug[col:, col]))
        if pivot_row != col:
            aug[[col, pivot_row]] = aug[[pivot_row, col]]
            steps.append((f"Swap R{col + 1} and R{pivot_row + 1}", aug.copy()))

        for row in range(col + 1, n):
            if abs(aug[row, col]) < TOLERANCE:
                continue
            factor = aug[row, col] / aug[col, col]
            aug[row] = aug[row] - factor * aug[col]
            aug[row, col] = 0.0
            steps.append((f"R{row + 1} = R{row + 1} - ({factor:.4g}) x R{col + 1}", aug.copy()))

    # Back substitution (solve from the last variable upwards)
    solution = np.zeros(n)
    for i in range(n - 1, -1, -1):
        solution[i] = (aug[i, -1] - np.dot(aug[i, i + 1:n], solution[i + 1:])) / aug[i, i]

    return {"status": "unique", "solution": solution.tolist(), "steps": steps,
            "message": "The system has a unique solution."}


def verify_with_numpy(A, b):
    """Cross-check the answer using NumPy's built-in solver."""
    return np.linalg.solve(np.array(A, dtype=float), np.array(b, dtype=float)).tolist()
