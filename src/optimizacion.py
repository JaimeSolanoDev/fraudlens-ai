
import pandas as pd
import numpy as np
import joblib
import json

from pathlib import Path

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    precision_recall_curve,
    confusion_matrix,
    average_precision_score
)

# ==========================================
# FRAUDLENS AI - OPTIMIZACION DEL UMBRAL
# ==========================================

# Rutas del proyecto
RUTA_BASE = Path(__file__).resolve().parent.parent
RUTA_DATASET = RUTA_BASE / "data" / "creditcard.csv"
RUTA_MODELOS = RUTA_BASE / "models"
RUTA_REPORTES = RUTA_BASE / "reports"

print("\n========== FRAUDLENS AI ==========")
print("OPTIMIZACION DEL UMBRAL")

# Cargar el dataset
df = pd.read_csv(RUTA_DATASET)

# Aplicar la misma limpieza del entrenamiento
df = df.drop_duplicates()

df = df.sort_values("Time").reset_index(drop=True)

# Variables utilizadas por el modelo
variables = [f"V{i}" for i in range(1, 29)]
variables.append("Amount")

# Mantener la misma division cronologica
corte_1 = df["Time"].iloc[int(len(df) * 0.60)]
corte_2 = df["Time"].iloc[int(len(df) * 0.80)]

# Utilizar solamente la validacion
validacion = df[
    (df["Time"] >= corte_1)
    & (df["Time"] < corte_2)
]

X_val = validacion[variables].copy()

X_val = X_val.replace(
    [np.inf, -np.inf],
    np.nan
)

y_val = validacion["Class"].astype(int)

if y_val.nunique() < 2:
    raise ValueError(
        "La validacion debe contener ambas clases."
    )

# Cargar el mejor modelo entrenado
modelo = joblib.load(
    RUTA_MODELOS / "modelo_fraude_v2.joblib"
)

print(
    "\nModelo:",
    type(modelo.named_steps["modelo"]).__name__
)

print(f"Transacciones de validacion: {len(X_val):,}")
print(f"Fraudes registrados: {y_val.sum()}")

# Obtener puntuaciones del modelo
probabilidades = modelo.predict_proba(X_val)[:, 1]

# Calcular Precision y Recall para cada umbral
precision, recall, umbrales = precision_recall_curve(
    y_val,
    probabilidades
)

# Calcular F1 para todos los umbrales disponibles
f1 = np.divide(
    2 * precision[:-1] * recall[:-1],
    precision[:-1] + recall[:-1],
    out=np.zeros_like(umbrales),
    where=(precision[:-1] + recall[:-1]) != 0
)

# Seleccionar el umbral con mayor F1
indice = np.argmax(f1)

mejor_umbral = float(umbrales[indice])

print("\n========== UMBRAL OPTIMIZADO ==========")

print(f"Umbral original: 0.500000")
print(f"Nuevo umbral: {mejor_umbral:.6f}")

# Funcion para evaluar cada umbral
def evaluar(nombre, umbral):

    predicciones = (
        probabilidades >= umbral
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_val,
        predicciones,
        labels=[0, 1]
    ).ravel()

    return {
        "Configuracion": nombre,
        "Umbral": float(umbral),

        "Accuracy": accuracy_score(
            y_val, predicciones
        ),

        "Precision": precision_score(
            y_val,
            predicciones,
            zero_division=0
        ),

        "Recall": recall_score(
            y_val,
            predicciones,
            zero_division=0
        ),

        "F1": f1_score(
            y_val,
            predicciones,
            zero_division=0
        ),

        "Fraudes_detectados": int(tp),
        "Fraudes_no_detectados": int(fn),
        "Falsas_alertas": int(fp),
        "Legitimas_correctas": int(tn)
    }

# Comparar los dos umbrales
resultados = [
    evaluar("Original", 0.5),
    evaluar("Optimizado", mejor_umbral)
]

tabla = pd.DataFrame(resultados)

print("\n========== COMPARACION ==========")

print(tabla.round(4).to_string(index=False))

# Mostrar resultados optimizados
resultado = resultados[1]

print("\n========== RESULTADOS OPTIMIZADOS ==========")

print(f"Precision: {resultado['Precision']:.2%}")
print(f"Recall: {resultado['Recall']:.2%}")
print(f"F1-Score: {resultado['F1']:.2%}")

print(
    f"Fraudes detectados: "
    f"{resultado['Fraudes_detectados']}"
)

print(
    f"Fraudes no detectados: "
    f"{resultado['Fraudes_no_detectados']}"
)

print(
    f"Falsas alertas: "
    f"{resultado['Falsas_alertas']}"
)

# Guardar comparacion
tabla.to_csv(
    RUTA_REPORTES / "optimizacion_umbral.csv",
    index=False
)

# Guardar configuracion del modelo
configuracion = {
    "proyecto": "FraudLens AI",
    "version": "2.0",

    "modelo": type(
        modelo.named_steps["modelo"]
    ).__name__,

    "umbral_original": 0.5,
    "umbral_optimizado": mejor_umbral,

    "average_precision_validacion": float(
        average_precision_score(
            y_val, probabilidades
        )
    ),

    "variables": variables,

    "criterio_optimizacion": "F1",

    "corte_entrenamiento": float(corte_1),
    "corte_prueba": float(corte_2),

    "evaluacion": "validacion"
}

# Guardar configuracion en JSON
with open(
    RUTA_MODELOS / "configuracion_modelo.json",
    "w",
    encoding="utf-8"
) as archivo:

    json.dump(
        configuracion,
        archivo,
        indent=4
    )

print("\nConfiguracion guardada correctamente.")

print(
    "Reporte: reports/optimizacion_umbral.csv"
)

print(
    "Configuracion: models/configuracion_modelo.json"
)

print("\nEl conjunto de prueba sigue reservado.")

print("\n========== OPTIMIZACION FINALIZADA ==========")
