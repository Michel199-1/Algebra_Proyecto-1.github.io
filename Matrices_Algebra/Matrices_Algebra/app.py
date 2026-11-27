import os

import numpy as np
from flask import Flask, jsonify, request


app = Flask(__name__)

TOLERANCE = 1e-10
CLEAN_TOLERANCE = 1e-12

OPERACIONES = {
    "traza": ("Traza", "Suma los elementos de la diagonal principal de una matriz cuadrada."),
    "suma": ("Suma", "Suma dos matrices que tengan exactamente las mismas dimensiones."),
    "resta": ("Resta", "Resta dos matrices que tengan exactamente las mismas dimensiones."),
    "escalar": ("Multiplicación por escalar", "Multiplica cada elemento de la matriz por un número."),
    "producto": ("Producto de 2 matrices", "Multiplica A por B; las columnas de A deben coincidir con las filas de B."),
    "transpuesta": ("Matriz transpuesta", "Intercambia las filas y las columnas de la matriz."),
    "determinante": ("Determinante", "Calcula el determinante de una matriz cuadrada."),
    "menor": ("Menor", "Calcula el determinante que queda al eliminar una fila y una columna."),
    "cofactor": ("Cofactor", "Aplica el signo correspondiente al menor seleccionado."),
    "matriz_menores": ("Matriz de menores", "Calcula todos los menores de una matriz cuadrada."),
    "matriz_cofactores": ("Matriz de cofactores", "Calcula todos los cofactores de una matriz cuadrada."),
    "rango": ("Rango", "Calcula el rango de la matriz mediante eliminación numérica."),
    "adjunta": ("Matriz adjunta", "Obtiene la transpuesta de la matriz de cofactores."),
    "inversa": ("Matriz inversa", "Calcula la inversa de una matriz cuadrada no singular."),
    "ecuaciones": ("Ecuaciones lineales simultáneas", "Resuelve el sistema A·x = B, donde B es un vector columna."),
    "valores_propios": ("Vectores y valores propios", "Calcula los valores propios de una matriz cuadrada y sus vectores asociados."),
}


class MatrixError(ValueError):
    pass


def parse_number(value, label):
    if isinstance(value, bool) or value is None:
        raise MatrixError(f"{label} debe ser un número real.")
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise MatrixError(f"{label} debe ser un número real.") from None
    if not np.isfinite(number):
        raise MatrixError(f"{label} debe ser un número finito.")
    return number


def parse_matrix(payload, name):
    raw = payload.get(name)
    label = "La matriz A" if name == "a" else "La matriz B"
    if not isinstance(raw, list) or not 1 <= len(raw) <= 3:
        raise MatrixError(f"{label} debe tener entre 1 y 3 filas.")

    rows = []
    columns = None
    for row_index, row in enumerate(raw, start=1):
        if not isinstance(row, list) or not 1 <= len(row) <= 3:
            raise MatrixError(f"{label} debe tener entre 1 y 3 columnas en cada fila.")
        if columns is None:
            columns = len(row)
        elif len(row) != columns:
            raise MatrixError(f"{label} debe tener el mismo número de columnas en todas las filas.")
        rows.append([
            parse_number(value, f"El elemento A{row_index}, {column_index}" if name == "a"
                         else f"El elemento B{row_index}, {column_index}")
            for column_index, value in enumerate(row, start=1)
        ])

    return np.array(rows, dtype=float)


def require_square(matrix, operation_name):
    if matrix.shape[0] != matrix.shape[1]:
        raise MatrixError(f"La operación {operation_name} requiere que la matriz A sea cuadrada.")


def parse_index(value, size, label):
    number = parse_number(value, label)
    if not number.is_integer() or not 1 <= number <= size:
        raise MatrixError(f"{label} debe ser un entero entre 1 y {size}.")
    return int(number) - 1


def format_real(value):
    if abs(value) < CLEAN_TOLERANCE:
        value = 0.0
    return f"{value:.8g}"


def format_number(value):
    if np.iscomplexobj(value):
        number = complex(value)
        real = 0.0 if abs(number.real) < CLEAN_TOLERANCE else number.real
        imaginary = 0.0 if abs(number.imag) < CLEAN_TOLERANCE else number.imag
        if imaginary == 0:
            return format_real(real)
        parts = []
        if real != 0:
            parts.append(format_real(real))
        sign = "+" if imaginary > 0 and parts else "-" if imaginary < 0 else ""
        parts.append(f"{sign}{format_real(abs(imaginary))}i")
        return "".join(parts)
    return format_real(float(value))


def matrix_result(matrix):
    values = np.asarray(matrix)
    if values.ndim == 1:
        values = values.reshape(-1, 1)
    return {
        "type": "matrix",
        "values": [[format_number(value) for value in row] for row in values.tolist()],
    }


def minor(matrix, row, column):
    reduced = np.delete(np.delete(matrix, row, axis=0), column, axis=1)
    if reduced.size == 0:
        return 1.0
    return float(np.linalg.det(reduced))


def cofactor_matrix(matrix):
    size = matrix.shape[0]
    return np.array([
        [((-1) ** (row + column)) * minor(matrix, row, column) for column in range(size)]
        for row in range(size)
    ], dtype=float)


def solve_system(matrix, vector):
    size = matrix.shape[0]
    rank = int(np.linalg.matrix_rank(matrix, tol=TOLERANCE))
    augmented_rank = int(np.linalg.matrix_rank(np.column_stack((matrix, vector)), tol=TOLERANCE))

    if augmented_rank > rank:
        return {
            "type": "system",
            "status": "inconsistent",
            "solution": None,
            "nullspace": [],
            "parameters": 0,
        }

    if rank == size:
        return {
            "type": "system",
            "status": "unique",
            "solution": matrix_result(np.linalg.solve(matrix, vector)),
            "nullspace": [],
            "parameters": 0,
        }

    solution = np.linalg.lstsq(matrix, vector, rcond=None)[0]
    _, singular_values, right_vectors = np.linalg.svd(matrix)
    numerical_rank = int(np.sum(singular_values > TOLERANCE))
    null_vectors = right_vectors[numerical_rank:].conj().T
    nullspace = [matrix_result(null_vectors[:, index]) for index in range(null_vectors.shape[1])]
    return {
        "type": "system",
        "status": "infinite",
        "solution": matrix_result(solution),
        "nullspace": nullspace,
        "parameters": size - rank,
    }


def calculate(payload):
    operation = payload.get("operation")
    if operation not in OPERACIONES:
        raise MatrixError("Selecciona una operación válida.")

    title, description = OPERACIONES[operation]
    matrix_a = parse_matrix(payload, "a")

    if operation in {"traza", "determinante", "menor", "cofactor", "matriz_menores",
                     "matriz_cofactores", "adjunta", "inversa", "ecuaciones", "valores_propios"}:
        require_square(matrix_a, title)

    if operation == "traza":
        result = {"type": "scalar", "label": "Traza(A)", "value": format_number(np.trace(matrix_a))}
    elif operation in {"suma", "resta"}:
        matrix_b = parse_matrix(payload, "b")
        if matrix_a.shape != matrix_b.shape:
            raise MatrixError("Para sumar o restar, las matrices A y B deben tener las mismas dimensiones.")
        result = matrix_result(matrix_a + matrix_b if operation == "suma" else matrix_a - matrix_b)
    elif operation == "escalar":
        scalar = parse_number(payload.get("escalar"), "El escalar")
        result = matrix_result(matrix_a * scalar)
    elif operation == "producto":
        matrix_b = parse_matrix(payload, "b")
        if matrix_a.shape[1] != matrix_b.shape[0]:
            raise MatrixError("El producto no puede realizarse: el número de columnas de A debe coincidir con el número de filas de B.")
        result = matrix_result(matrix_a @ matrix_b)
    elif operation == "transpuesta":
        result = matrix_result(matrix_a.T)
    elif operation == "determinante":
        result = {"type": "scalar", "label": "det(A)", "value": format_number(np.linalg.det(matrix_a))}
    elif operation in {"menor", "cofactor"}:
        size = matrix_a.shape[0]
        row = parse_index(payload.get("fila", 1), size, "La fila")
        column = parse_index(payload.get("columna", 1), size, "La columna")
        value = minor(matrix_a, row, column)
        label = f"Menor en A{row + 1},{column + 1}"
        if operation == "cofactor":
            value *= (-1) ** (row + column)
            label = f"Cofactor en A{row + 1},{column + 1}"
        result = {"type": "scalar", "label": label, "value": format_number(value)}
    elif operation == "matriz_menores":
        size = matrix_a.shape[0]
        result = matrix_result(np.array([
            [minor(matrix_a, row, column) for column in range(size)]
            for row in range(size)
        ], dtype=float))
    elif operation == "matriz_cofactores":
        result = matrix_result(cofactor_matrix(matrix_a))
    elif operation == "rango":
        rank = int(np.linalg.matrix_rank(matrix_a, tol=TOLERANCE))
        result = {
            "type": "scalar",
            "label": "rango(A)",
            "value": str(rank),
            "detail": f"Calculado con una tolerancia numérica de {TOLERANCE:g}.",
        }
    elif operation == "adjunta":
        result = matrix_result(cofactor_matrix(matrix_a).T)
    elif operation == "inversa":
        size = matrix_a.shape[0]
        if np.linalg.matrix_rank(matrix_a, tol=TOLERANCE) < size:
            raise MatrixError("La matriz A no tiene inversa porque es singular.")
        result = matrix_result(np.linalg.inv(matrix_a))
    elif operation == "ecuaciones":
        matrix_b = parse_matrix(payload, "b")
        if matrix_b.shape != (matrix_a.shape[0], 1):
            raise MatrixError("Para resolver ecuaciones, B debe ser un vector columna con tantas filas como A.")
        result = solve_system(matrix_a, matrix_b)
    else:
        eigenvalues, eigenvectors = np.linalg.eig(matrix_a)
        complete_basis = bool(np.linalg.matrix_rank(eigenvectors, tol=TOLERANCE) == matrix_a.shape[0])
        result = {
            "type": "eigen",
            "entries": [
                {
                    "value": format_number(eigenvalues[index]),
                    "vector": matrix_result(eigenvectors[:, index]),
                }
                for index in range(len(eigenvalues))
            ],
            "complete_basis": complete_basis,
        }

    return {
        "ok": True,
        "title": title,
        "description": description,
        "result": result,
    }


@app.get("/")
def index():
    from flask import render_template
    return render_template("index.html")


@app.post("/api/calcular")
def api_calcular():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(ok=False, message="La solicitud debe contener datos en formato JSON."), 400
    try:
        return jsonify(calculate(payload))
    except MatrixError as error:
        return jsonify(ok=False, message=str(error)), 400
    except np.linalg.LinAlgError:
        return jsonify(ok=False, message="No fue posible completar el cálculo numérico con estos valores."), 400


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=False)
