
import pandas as pd
import numpy as np
import joblib
import json

from pathlib import Path

from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    precision_recall_curve,
    confusion_matrix
)

# Rutas del proyecto
RUTA_BASE = Path(__file__).resolve().parent.parent
RUTA_DATASET = RUTA_BASE / "data" / "creditcard.csv"
RUTA_MODELOS = RUTA_BASE / "models"
RUTA_REPORTES = RUTA_BASE / "reports"

print("\n========== FRAUDLENS AI ==========")
print("SELECCION DEL MODELO DEFINITIVO")

# Cargar y preparar los datos
df = pd.read_csv(RUTA_DATASET)

df = df.drop_duplicates()
df = df.sort_values("Time").reset_index(drop=True)

variables = [f"V{i}" for i in range(1, 29)]
variables.append("Amount")

X = df[variables].replace(
    [np.inf, -np.inf], np.nan
)

y = df["Class"].astype(int)

# Mantener la division cronologica original
corte_1 = df["Time"].iloc[int(len(df) * 0.60)]
corte_2 = df["Time"].iloc[int(len(df) * 0.80)]

train = df["Time"] < corte_1

val = (
    (df["Time"] >= corte_1)
    & (df["Time"] < corte_2)
)

X_train = X.loc[train]
y_train = y.loc[train]

X_val = X.loc[val]
y_val = y.loc[val]

if y_train.nunique() < 2 or y_val.nunique() < 2:
    raise ValueError(
        "Entrenamiento y validacion necesitan ambas clases."
    )

# Modelos que vamos a comparar
modelos = {

    "Regresion Logistica": LogisticRegression(
        max_iter=1500,
        class_weight="balanced",
        random_state=42
    ),

    "Gradient Boosting": HistGradientBoostingClassifier(
        max_iter=150,
        learning_rate=0.08,
        max_depth=5,
        min_samples_leaf=20,
        l2_regularization=1.0,
        class_weight="balanced",
        early_stopping=False,
        random_state=42
    )
}

resultados = []

mejor_modelo = None
mejor_nombre = None
mejor_umbral = None
mejor_criterio = (-1, -1, -1)

# Entrenar y optimizar cada modelo
for nombre, algoritmo in modelos.items():

    print(f"\nEntrenando: {nombre}", flush=True)

    modelo = Pipeline([

        ("imputacion",
         SimpleImputer(strategy="median")),

        ("escalado",
         StandardScaler()),

        ("modelo", algoritmo)

    ])

    modelo.fit(X_train, y_train)

    probabilidades = modelo.predict_proba(
        X_val
    )[:, 1]

    # Buscar el mejor umbral
    precision, recall, umbrales = precision_recall_curve(
        y_val,
        probabilidades
    )

    valores_f1 = np.divide(
        2 * precision[:-1] * recall[:-1],
        precision[:-1] + recall[:-1],
        out=np.zeros_like(umbrales),
        where=(precision[:-1] + recall[:-1]) != 0
    )

    indice = np.argmax(valores_f1)

    umbral = float(umbrales[indice])

    predicciones = (
        probabilidades >= umbral
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_val,
        predicciones,
        labels=[0, 1]
    ).ravel()

    # Calcular metricas optimizadas
    resultado = {

        "Modelo": nombre,

        "Umbral": umbral,

        "Accuracy": accuracy_score(
            y_val, predicciones
        ),

        "Precision": precision_score(
            y_val, predicciones,
            zero_division=0
        ),

        "Recall": recall_score(
            y_val, predicciones,
            zero_division=0
        ),

        "F1": f1_score(
            y_val, predicciones,
            zero_division=0
        ),

        "ROC_AUC": roc_auc_score(
            y_val, probabilidades
        ),

        "Average_Precision": average_precision_score(
            y_val, probabilidades
        ),

        "Fraudes_detectados": int(tp),

        "Fraudes_no_detectados": int(fn),

        "Falsas_alertas": int(fp),

        "Legitimas_correctas": int(tn)
    }

    resultados.append(resultado)

    print(f"Umbral: {umbral:.17g}")
    print(f"Precision: {resultado['Precision']:.2%}")
    print(f"Recall: {resultado['Recall']:.2%}")
    print(f"F1-Score: {resultado['F1']:.2%}")
    print(f"Fraudes detectados: {tp}")
    print(f"Fraudes no detectados: {fn}")
    print(f"Falsas alertas: {fp}")

    # Seleccionar por F1, Precision y Average Precision
    criterio = (
        resultado["F1"],
        resultado["Precision"],
        resultado["Average_Precision"]
    )

    if criterio > mejor_criterio:

        mejor_criterio = criterio
        mejor_modelo = modelo
        mejor_nombre = nombre
        mejor_umbral = umbral

# Crear tabla comparativa
tabla = pd.DataFrame(resultados)

tabla = tabla.sort_values(
    ["F1", "Precision", "Average_Precision"],
    ascending=False
)

print("\n========== COMPARACION FINAL ==========")

print(tabla.round(4).to_string(index=False))

# Guardar resultados
tabla.to_csv(
    RUTA_REPORTES / "comparacion_optimizada.csv",
    index=False
)

# Guardar el modelo seleccionado
joblib.dump(
    mejor_modelo,
    RUTA_MODELOS / "modelo_final.joblib"
)

# Guardar configuracion definitiva
configuracion = {

    "proyecto": "FraudLens AI",

    "version": "2.0",

    "modelo": mejor_nombre,

    "umbral": mejor_umbral,

    "f1_validacion": float(mejor_criterio[0]),

    "variables": variables,

    "corte_entrenamiento": float(corte_1),

    "corte_prueba": float(corte_2),

    "criterio_seleccion": "F1",

    "estado": "Pendiente de prueba final"
}

with open(
    RUTA_MODELOS / "configuracion_final.json",
    "w",
    encoding="utf-8"
) as archivo:

    json.dump(
        configuracion,
        archivo,
        indent=4
    )

print("\n========== MODELO SELECCIONADO ==========")

print(f"Modelo: {mejor_nombre}")
print(f"Umbral: {mejor_umbral:.17g}")
print(f"F1-Score: {mejor_criterio[0]:.2%}")

print("\nModelo y configuracion guardados.")

print("El conjunto de prueba sigue reservado.")

print("\n========== SELECCION FINALIZADA ==========")
