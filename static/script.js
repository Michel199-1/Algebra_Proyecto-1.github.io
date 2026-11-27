const operations = {
    traza: {
        title: "Traza",
        description: "Suma los elementos de la diagonal principal de una matriz cuadrada.",
        square: true,
    },
    suma: {
        title: "Suma",
        description: "Suma dos matrices que tengan exactamente las mismas dimensiones.",
        needsB: true,
        sameShape: true,
    },
    resta: {
        title: "Resta",
        description: "Resta dos matrices que tengan exactamente las mismas dimensiones.",
        needsB: true,
        sameShape: true,
    },
    escalar: {
        title: "Multiplicación por escalar",
        description: "Multiplica cada elemento de la matriz por un número.",
        needsScalar: true,
    },
    producto: {
        title: "Producto de 2 matrices",
        description: "Multiplica A por B; las columnas de A deben coincidir con las filas de B.",
        needsB: true,
        product: true,
    },
    transpuesta: {
        title: "Matriz transpuesta",
        description: "Intercambia las filas y las columnas de la matriz.",
    },
    determinante: {
        title: "Determinante",
        description: "Calcula el determinante de una matriz cuadrada.",
        square: true,
    },
    menor: {
        title: "Menor",
        description: "Calcula el determinante que queda al eliminar una fila y una columna.",
        square: true,
        needsPosition: true,
    },
    cofactor: {
        title: "Cofactor",
        description: "Aplica el signo correspondiente al menor seleccionado.",
        square: true,
        needsPosition: true,
    },
    matriz_menores: {
        title: "Matriz de menores",
        description: "Calcula todos los menores de una matriz cuadrada.",
        square: true,
    },
    matriz_cofactores: {
        title: "Matriz de cofactores",
        description: "Calcula todos los cofactores de una matriz cuadrada.",
        square: true,
    },
    rango: {
        title: "Rango",
        description: "Calcula el rango de la matriz mediante eliminación numérica.",
    },
    adjunta: {
        title: "Matriz adjunta",
        description: "Obtiene la transpuesta de la matriz de cofactores.",
        square: true,
    },
    inversa: {
        title: "Matriz inversa",
        description: "Calcula la inversa de una matriz cuadrada no singular.",
        square: true,
    },
    ecuaciones: {
        title: "Ecuaciones lineales simultáneas",
        description: "Resuelve el sistema A·x = B, donde B es un vector columna.",
        square: true,
        needsB: true,
        equations: true,
    },
    valores_propios: {
        title: "Vectores y valores propios",
        description: "Calcula los valores propios de una matriz cuadrada y sus vectores asociados.",
        square: true,
    },
};

const initialA = [
    [2, 1, 0],
    [1, 3, 1],
    [0, 1, 2],
];
const initialB = [
    [1, 2],
    [3, 4],
];
const dimensions = {
    a: { rows: 3, cols: 3 },
    b: { rows: 2, cols: 2 },
};
const matrixInputs = { a: [], b: [] };
const element = {
    form: document.getElementById("calculator"),
    operation: document.getElementById("operation"),
    description: document.getElementById("operation-description"),
    requirement: document.getElementById("operation-requirement"),
    panelB: document.getElementById("panel-b"),
    panelScalar: document.getElementById("panel-scalar"),
    panelPosition: document.getElementById("panel-position"),
    rowsA: document.getElementById("rows-a"),
    colsA: document.getElementById("cols-a"),
    rowsB: document.getElementById("rows-b"),
    colsB: document.getElementById("cols-b"),
    gridA: document.getElementById("grid-a"),
    gridB: document.getElementById("grid-b"),
    matrixBSubtitle: document.getElementById("matrix-b-subtitle"),
    matrixBHint: document.getElementById("matrix-b-hint"),
    scalar: document.getElementById("scalar"),
    minorRow: document.getElementById("minor-row"),
    minorColumn: document.getElementById("minor-column"),
    calculateButton: document.getElementById("calculate-button"),
    resetButton: document.getElementById("reset-button"),
    resultPanel: document.getElementById("result-panel"),
    resultContent: document.getElementById("result-content"),
};
let rememberedB = { rows: 2, cols: 2 };
let currentOperation = "determinante";

function createMatrixGrid(key, container, initialValues) {
    const table = document.createElement("table");
    table.className = "matrix-input";
    table.setAttribute("aria-label", `Entradas de la matriz ${key.toUpperCase()}`);
    const body = document.createElement("tbody");

    for (let row = 0; row < 3; row += 1) {
        const tableRow = document.createElement("tr");
        matrixInputs[key][row] = [];
        for (let column = 0; column < 3; column += 1) {
            const cell = document.createElement("td");
            const input = document.createElement("input");
            input.type = "number";
            input.step = "any";
            input.inputMode = "decimal";
            input.required = true;
            input.dataset.row = String(row);
            input.dataset.column = String(column);
            input.setAttribute("aria-label", `Matriz ${key.toUpperCase()}, fila ${row + 1}, columna ${column + 1}`);
            input.value = String(initialValues[row]?.[column] ?? 0);
            cell.append(input);
            tableRow.append(cell);
            matrixInputs[key][row][column] = input;
        }
        body.append(tableRow);
    }

    table.append(body);
    container.append(table);
}

function syncMatrix(key) {
    const { rows, cols } = dimensions[key];
    const rowsSelect = key === "a" ? element.rowsA : element.rowsB;
    const colsSelect = key === "a" ? element.colsA : element.colsB;
    rowsSelect.value = String(rows);
    colsSelect.value = String(cols);

    for (let row = 0; row < 3; row += 1) {
        for (let column = 0; column < 3; column += 1) {
            const input = matrixInputs[key][row][column];
            const visible = row < rows && column < cols;
            const active = key === "a" || !element.panelB.hidden;
            input.closest("td").hidden = !visible;
            input.required = visible && active;
            input.disabled = !visible || !active;
        }
    }
}

function updatePositionOptions() {
    const size = dimensions.a.rows;
    [element.minorRow, element.minorColumn].forEach((select) => {
        const previous = Number(select.value) || 1;
        select.replaceChildren();
        for (let index = 1; index <= size; index += 1) {
            const option = document.createElement("option");
            option.value = String(index);
            option.textContent = String(index);
            select.append(option);
        }
        select.value = String(Math.min(previous, size));
    });
}

function updateOperationControls() {
    const definition = operations[currentOperation];
    element.description.textContent = definition.description;
    element.requirement.textContent = definition.square ? "La matriz A debe ser cuadrada." : "";
    element.panelB.hidden = !definition.needsB;
    element.panelScalar.hidden = !definition.needsScalar;
    element.panelPosition.hidden = !definition.needsPosition;
    element.scalar.required = Boolean(definition.needsScalar);
    element.scalar.disabled = !definition.needsScalar;

    const wasEquations = element.rowsB.disabled;
    if (definition.equations) {
        if (!wasEquations) {
            rememberedB = { ...dimensions.b };
        }
        dimensions.b = { rows: dimensions.a.rows, cols: 1 };
        element.rowsB.disabled = true;
        element.colsB.disabled = true;
        element.matrixBSubtitle.textContent = "Vector de términos independientes.";
        element.matrixBHint.textContent = "B debe tener una columna y tantas filas como la matriz A.";
    } else {
        if (wasEquations) {
            dimensions.b = { ...rememberedB };
        }
        element.rowsB.disabled = false;
        element.colsB.disabled = false;
        element.matrixBSubtitle.textContent = "Introduce la segunda matriz.";
        if (definition.sameShape) {
            dimensions.b = { ...dimensions.a };
            element.matrixBHint.textContent = "A y B deben tener las mismas dimensiones.";
        } else if (definition.product) {
            dimensions.b.rows = dimensions.a.cols;
            element.matrixBHint.textContent = "Las columnas de A deben coincidir con las filas de B.";
        } else {
            element.matrixBHint.textContent = "";
        }
    }

    syncMatrix("a");
    syncMatrix("b");
    updatePositionOptions();
}

function readMatrix(key) {
    const { rows, cols } = dimensions[key];
    const values = [];
    for (let row = 0; row < rows; row += 1) {
        const currentRow = [];
        for (let column = 0; column < cols; column += 1) {
            const raw = matrixInputs[key][row][column].value.trim();
            const value = Number(raw);
            if (raw === "" || !Number.isFinite(value)) {
                throw new Error(`Revisa el valor de la matriz ${key.toUpperCase()} en la fila ${row + 1}, columna ${column + 1}.`);
            }
            currentRow.push(value);
        }
        values.push(currentRow);
    }
    return values;
}

function createNode(tag, className, text) {
    const node = document.createElement(tag);
    if (className) {
        node.className = className;
    }
    if (text !== undefined) {
        node.textContent = text;
    }
    return node;
}

function appendMatrix(container, matrix) {
    const table = createNode("table", "output-matrix");
    table.setAttribute("aria-label", "Matriz resultante");
    const body = document.createElement("tbody");
    matrix.values.forEach((row) => {
        const tableRow = document.createElement("tr");
        row.forEach((value) => {
            const cell = document.createElement("td");
            cell.textContent = value;
            tableRow.append(cell);
        });
        body.append(tableRow);
    });
    table.append(body);
    container.append(table);
}

function showEmptyResult() {
    element.resultPanel.classList.remove("is-error", "is-success");
    element.resultPanel.setAttribute("aria-busy", "false");
    element.resultContent.replaceChildren();
    const empty = createNode("div", "empty-result");
    empty.append(createNode("span", "empty-symbol", "="));
    const text = document.createElement("div");
    text.append(createNode("h2", "", "Tu resultado aparecerá aquí"));
    text.append(createNode("p", "", "Completa la matriz y pulsa “Calcular resultado”."));
    empty.append(text);
    element.resultContent.append(empty);
}

function showError(message) {
    element.resultPanel.classList.remove("is-success");
    element.resultPanel.classList.add("is-error");
    element.resultPanel.setAttribute("aria-busy", "false");
    element.resultContent.replaceChildren();
    element.resultContent.append(createNode("p", "result-kicker", "Revisa los datos"));
    element.resultContent.append(createNode("h2", "result-title", "No se pudo realizar la operación"));
    element.resultContent.append(createNode("p", "error-message", message));
}

function showLoading() {
    element.resultPanel.classList.remove("is-error", "is-success");
    element.resultPanel.setAttribute("aria-busy", "true");
    element.resultContent.replaceChildren();
    const loading = createNode("div", "loading-result");
    loading.append(createNode("span", "spinner"));
    loading.append(createNode("span", "", "Calculando resultado…"));
    element.resultContent.append(loading);
}

function renderResult(data) {
    const result = data.result;
    element.resultPanel.classList.remove("is-error");
    element.resultPanel.classList.add("is-success");
    element.resultPanel.setAttribute("aria-busy", "false");
    element.resultContent.replaceChildren();

    const header = createNode("div", "result-header");
    const heading = document.createElement("div");
    heading.append(createNode("p", "result-kicker", "Resultado"));
    heading.append(createNode("h2", "result-title", data.title));
    header.append(heading);
    element.resultContent.append(header);
    element.resultContent.append(createNode("p", "result-description", data.description));

    if (result.type === "matrix") {
        const shape = createNode("span", "result-shape", `${result.values.length} × ${result.values[0].length}`);
        header.append(shape);
        appendMatrix(element.resultContent, result);
    } else if (result.type === "scalar") {
        const card = createNode("div", "scalar-result");
        card.append(createNode("span", "scalar-label", result.label));
        card.append(createNode("span", "scalar-value", result.value));
        element.resultContent.append(card);
        if (result.detail) {
            element.resultContent.append(createNode("p", "result-detail", result.detail));
        }
    } else if (result.type === "eigen") {
        element.resultContent.append(createNode("h3", "result-section-title", "Valores y vectores propios"));
        const list = createNode("div", "eigen-list");
        result.entries.forEach((entry, index) => {
            const item = createNode("div", "eigen-item");
            const value = createNode("div", "eigen-value");
            value.append(createNode("strong", "", `λ${index + 1} = `));
            value.append(document.createTextNode(entry.value));
            item.append(value);
            appendMatrix(item, entry.vector);
            list.append(item);
        });
        element.resultContent.append(list);
        if (!result.complete_basis) {
            element.resultContent.append(createNode(
                "p",
                "notice notice-warning",
                "La matriz no tiene una base completa de vectores propios; los vectores mostrados son linealmente dependientes.",
            ));
        }
    } else if (result.type === "system") {
        if (result.status === "inconsistent") {
            element.resultContent.append(createNode(
                "p",
                "notice notice-warning",
                "El sistema no tiene solución porque las ecuaciones son inconsistentes.",
            ));
        } else if (result.status === "unique") {
            element.resultContent.append(createNode("h3", "result-section-title", "Solución única"));
            appendMatrix(element.resultContent, result.solution);
        } else {
            element.resultContent.append(createNode(
                "p",
                "notice",
                `El sistema tiene infinitas soluciones y ${result.parameters} ${result.parameters === 1 ? "parámetro libre" : "parámetros libres"}.`,
            ));
            element.resultContent.append(createNode("h3", "result-section-title", "Una solución particular"));
            appendMatrix(element.resultContent, result.solution);
            element.resultContent.append(createNode("h3", "result-section-title", "Base del espacio nulo"));
            const list = createNode("div", "eigen-list");
            result.nullspace.forEach((vector, index) => {
                const item = createNode("div", "eigen-item");
                item.append(createNode("span", "eigen-value", `v${index + 1}`));
                appendMatrix(item, vector);
                list.append(item);
            });
            element.resultContent.append(list);
            element.resultContent.append(createNode(
                "p",
                "result-detail",
                "Todas las soluciones se obtienen sumando a la solución particular una combinación lineal de estos vectores.",
            ));
        }
    }
}

element.operation.addEventListener("change", () => {
    currentOperation = element.operation.value;
    updateOperationControls();
});

[element.rowsA, element.colsA].forEach((select) => {
    select.addEventListener("change", () => {
        dimensions.a.rows = Number(element.rowsA.value);
        dimensions.a.cols = Number(element.colsA.value);
        const definition = operations[currentOperation];
        if (definition.sameShape) {
            dimensions.b = { ...dimensions.a };
        } else if (definition.product) {
            dimensions.b.rows = dimensions.a.cols;
        } else if (definition.equations) {
            dimensions.b.rows = dimensions.a.rows;
        }
        syncMatrix("a");
        syncMatrix("b");
        updatePositionOptions();
    });
});

[element.rowsB, element.colsB].forEach((select) => {
    select.addEventListener("change", () => {
        dimensions.b.rows = Number(element.rowsB.value);
        dimensions.b.cols = Number(element.colsB.value);
        syncMatrix("b");
    });
});

element.form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!element.form.reportValidity()) {
        return;
    }

    let payload;
    try {
        const definition = operations[currentOperation];
        payload = {
            operation: currentOperation,
            a: readMatrix("a"),
            fila: Number(element.minorRow.value),
            columna: Number(element.minorColumn.value),
        };
        if (definition.needsB) {
            payload.b = readMatrix("b");
        }
        if (definition.needsScalar) {
            const scalar = Number(element.scalar.value);
            if (element.scalar.value.trim() === "" || !Number.isFinite(scalar)) {
                throw new Error("Introduce un valor numérico para el escalar.");
            }
            payload.escalar = scalar;
        }
    } catch (error) {
        showError(error.message);
        return;
    }

    showLoading();
    element.calculateButton.disabled = true;

    try {
        const response = await fetch("/api/calcular", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        const data = await response.json();
        if (!response.ok || !data.ok) {
            throw new Error(data.message || "El servidor no pudo procesar la solicitud.");
        }
        renderResult(data);
    } catch (error) {
        showError(error.message || "No fue posible conectar con el servidor.");
    } finally {
        element.calculateButton.disabled = false;
        element.calculateButton.querySelector(".button-label").textContent = "Calcular resultado";
    }
});

element.resetButton.addEventListener("click", () => {
    dimensions.a = { rows: 3, cols: 3 };
    dimensions.b = { rows: 2, cols: 2 };
    rememberedB = { rows: 2, cols: 2 };
    currentOperation = "determinante";
    element.operation.value = currentOperation;
    element.scalar.value = "2";
    for (let row = 0; row < 3; row += 1) {
        for (let column = 0; column < 3; column += 1) {
            matrixInputs.a[row][column].value = String(initialA[row]?.[column] ?? 0);
            matrixInputs.b[row][column].value = String(initialB[row]?.[column] ?? 0);
        }
    }
    updateOperationControls();
    showEmptyResult();
});

createMatrixGrid("a", element.gridA, initialA);
createMatrixGrid("b", element.gridB, initialB);
updateOperationControls();
