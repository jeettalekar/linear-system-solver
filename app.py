"""
app.py
Streamlit user interface for the Linear System Solver Suite.
Run with:  streamlit run app.py
"""

import streamlit as st

import database
from solver import (VARIABLES, format_equation, matrix_to_latex,
                    solve_system, verify_with_numpy)

st.set_page_config(page_title="Linear System Solver Suite", page_icon="🧮")
database.init_db()  # make sure the table exists


# ---------------------------------------------------------------- Solver page
def solver_page():
    st.title("🧮 Linear System Solver Suite")
    st.write(
        "Solve systems of linear equations with **2 or 3 variables** using "
        "**Gaussian Elimination**. Enter the coefficients below and press **Solve**."
    )

    n = st.radio("Number of variables", [2, 3], horizontal=True)
    variables = VARIABLES[:n]

    st.subheader("Enter the equations")
    st.caption("Each row is one equation:  a·x + b·y (+ c·z) = d")

    A, b = [], []
    for i in range(n):
        cols = st.columns(n + 1)
        row = []
        for j in range(n):
            row.append(cols[j].number_input(
                f"{variables[j]} (eq {i + 1})", value=0.0, step=1.0,
                key=f"a_{n}_{i}_{j}"))
        const = cols[n].number_input(
            f"constant (eq {i + 1})", value=0.0, step=1.0, key=f"b_{n}_{i}")
        A.append(row)
        b.append(const)

    if st.button("Solve", type="primary"):
        # Validate: an equation with all-zero coefficients is not a real equation
        if any(all(v == 0 for v in row) for row in A):
            st.error("Each equation needs at least one non-zero coefficient.")
            return

        result = solve_system(A, b)
        equations = " ; ".join(format_equation(A[i] + [b[i]], variables) for i in range(n))

        # ---- Results section
        st.header("Results")
        st.subheader("Your equations")
        for i in range(n):
            st.write(f"**Eq {i + 1}:** {format_equation(A[i] + [b[i]], variables)}")

        st.subheader("Coefficient matrix A")
        st.latex(matrix_to_latex(A))
        st.subheader("Augmented matrix [A | b]")
        st.latex(matrix_to_latex([A[i] + [b[i]] for i in range(n)], augmented=True))

        if result["status"] == "unique":
            st.subheader("Gaussian Elimination steps")
            for number, (text, matrix) in enumerate(result["steps"][1:], start=1):
                st.write(f"**Step {number}:** {text}")
                st.latex(matrix_to_latex(matrix, augmented=True))

            st.subheader("Final solution")
            solution = result["solution"]
            for name, value in zip(variables, solution):
                st.success(f"{name} = {value:.4f}")
            check = verify_with_numpy(A, b)
            st.caption("NumPy check (np.linalg.solve): "
                       + ", ".join(f"{v:.4f}" for v in check))
            result_text = ", ".join(f"{nm} = {v:.4f}" for nm, v in zip(variables, solution))
        else:
            st.warning(result["message"])
            result_text = result["message"]

        database.save_record(n, equations, result_text)
        st.info("This calculation was saved to the history.")


# --------------------------------------------------------------- History page
def history_page():
    st.title("📜 Calculation History")
    records = database.get_all_records()

    if not records:
        st.info("No calculations saved yet.")
        return

    for rec_id, num_vars, equations, result, created in records:
        with st.expander(f"#{rec_id} | {num_vars} variables | {created}"):
            st.write("**Equations:**")
            for eq in equations.split(" ; "):
                st.write(f"- {eq}")
            st.write(f"**Result:** {result}")
            if st.button("Delete this record", key=f"del_{rec_id}"):
                database.delete_record(rec_id)
                st.rerun()

    if st.button("Delete ALL records"):
        database.clear_all()
        st.rerun()


# ------------------------------------------------------------------ Navigation
page = st.sidebar.radio("Menu", ["Solver", "History"])
if page == "Solver":
    solver_page()
else:
    history_page()
