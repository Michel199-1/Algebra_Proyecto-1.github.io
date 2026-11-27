import unittest

import numpy as np

from app import app


class MatrixApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.matrix = [[2, 1, 0], [1, 3, 1], [0, 1, 2]]

    def calculate(self, operation, **values):
        payload = {"operation": operation, "a": self.matrix, **values}
        return self.client.post("/api/calcular", json=payload)

    def test_home_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("MatrizLab", response.data.decode("utf-8"))

    def test_all_sixteen_operations(self):
        cases = {
            "traza": "scalar",
            "suma": "matrix",
            "resta": "matrix",
            "escalar": "matrix",
            "producto": "matrix",
            "transpuesta": "matrix",
            "determinante": "scalar",
            "menor": "scalar",
            "cofactor": "scalar",
            "matriz_menores": "matrix",
            "matriz_cofactores": "matrix",
            "rango": "scalar",
            "adjunta": "matrix",
            "inversa": "matrix",
            "ecuaciones": "system",
            "valores_propios": "eigen",
        }
        for operation, result_type in cases.items():
            with self.subTest(operation=operation):
                values = {}
                if operation in {"suma", "resta"}:
                    values["b"] = [[1, 0, 1], [0, 1, 1], [1, 1, 0]]
                if operation == "producto":
                    values["b"] = [[1, 0], [0, 1], [1, 1]]
                if operation == "escalar":
                    values["escalar"] = -2
                if operation == "ecuaciones":
                    values["b"] = [[1], [2], [3]]
                response = self.calculate(operation, **values)
                self.assertEqual(response.status_code, 200)
                data = response.get_json()
                self.assertTrue(data["ok"])
                self.assertEqual(data["result"]["type"], result_type)

    def test_known_results(self):
        trace = self.calculate("traza").get_json()["result"]
        determinant = self.calculate("determinante").get_json()["result"]
        smaller = self.calculate("menor", fila=2, columna=2).get_json()["result"]
        cofactor = self.calculate("cofactor", fila=2, columna=2).get_json()["result"]
        self.assertEqual(trace["value"], "7")
        self.assertEqual(determinant["value"], "8")
        self.assertEqual(smaller["value"], "4")
        self.assertEqual(cofactor["value"], "4")

    def test_matrix_operations_with_rectangular_input(self):
        response = self.client.post("/api/calcular", json={
            "operation": "transpuesta",
            "a": [[1, 2, 3], [4, 5, 6]],
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["result"]["values"], [["1", "4"], ["2", "5"], ["3", "6"]])

    def test_inverse_matches_identity(self):
        inverse = np.array(self.calculate("inversa").get_json()["result"]["values"], dtype=float)
        np.testing.assert_allclose(np.array(self.matrix) @ inverse, np.eye(3), atol=1e-7)

    def test_incompatible_shapes_return_helpful_errors(self):
        cases = [
            ("suma", {"b": [[1, 2]]}),
            ("producto", {"b": [[1, 2, 3]]}),
            ("ecuaciones", {"b": [[1], [2]]}),
        ]
        for operation, values in cases:
            with self.subTest(operation=operation):
                response = self.calculate(operation, **values)
                self.assertEqual(response.status_code, 400)
                self.assertFalse(response.get_json()["ok"])
                self.assertTrue(response.get_json()["message"])

    def test_singular_matrix_has_no_inverse(self):
        response = self.client.post("/api/calcular", json={
            "operation": "inversa",
            "a": [[1, 2], [2, 4]],
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn("singular", response.get_json()["message"])

    def test_square_requirement(self):
        response = self.client.post("/api/calcular", json={
            "operation": "determinante",
            "a": [[1, 2, 3], [4, 5, 6]],
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn("cuadrada", response.get_json()["message"])

    def test_invalid_minor_position(self):
        response = self.calculate("menor", fila=4, columna=1)
        self.assertEqual(response.status_code, 400)
        self.assertIn("entre 1 y 3", response.get_json()["message"])

    def test_one_by_one_minor_is_one(self):
        response = self.client.post("/api/calcular", json={
            "operation": "menor",
            "a": [[5]],
            "fila": 1,
            "columna": 1,
        })
        self.assertEqual(response.get_json()["result"]["value"], "1")

    def test_inconsistent_system(self):
        response = self.client.post("/api/calcular", json={
            "operation": "ecuaciones",
            "a": [[1, 2], [2, 4]],
            "b": [[1], [3]],
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["result"]["status"], "inconsistent")

    def test_system_with_infinite_solutions(self):
        response = self.client.post("/api/calcular", json={
            "operation": "ecuaciones",
            "a": [[1, 2], [2, 4]],
            "b": [[1], [2]],
        })
        result = response.get_json()["result"]
        self.assertEqual(result["status"], "infinite")
        self.assertEqual(result["parameters"], 1)
        self.assertEqual(len(result["nullspace"]), 1)

    def test_complex_eigenvalues(self):
        response = self.client.post("/api/calcular", json={
            "operation": "valores_propios",
            "a": [[0, -1], [1, 0]],
        })
        values = [entry["value"] for entry in response.get_json()["result"]["entries"]]
        self.assertTrue(all("i" in value for value in values))

    def test_non_finite_numbers_are_rejected(self):
        response = self.client.post("/api/calcular", json={
            "operation": "traza",
            "a": [["NaN"]],
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn("finito", response.get_json()["message"])

    def test_unknown_operation(self):
        response = self.calculate("operacion_inexistente")
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
