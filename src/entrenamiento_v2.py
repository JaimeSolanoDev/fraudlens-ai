
import pandas as pd
import numpy as np
import joblib
import time

from pathlib import Path

from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score
)

# ==========================================
# FRAUDLENS AI - ENTRENAMIENTO V2
# ==========================================

# Rutas del proyecto
RUTA_BASE = Path(__file__).resolve().parent.parent
RUTA_DATASET = RUTA_BASE / "data" / "creditcard.csv"
RUTA_MODELOS = RUTA_BASE / "models"
RUTA_REPORTES = RUTA_BASE / "reports"

RUTA_MODELOS.mkdir(exist_ok=True)
RUTA_REPORTES.mkdir(exist_ok=True)

# Cargar el dataset
print("\n========== FRAUDLENS AI ==========")
print("ENTRENAMIENTO VERSION 2.0")

print("\nCargando dataset de Kaggle...")

df = pd.read_csv(RUTA_DATASET)

print(f"Registros originales: {len(df):,}")
print(f"Columnas: {df.shape[1]}")

# Verificar las columnas requeridas
variables = [f"V{i}" for i in range(1, 29)]
variables.append("Amount")

requeridas = variables + ["Time", "Class"]

faltantes = set(requeridas) - set(df.columns)

if faltantes:
    raise ValueError(
        f"Faltan columnas requeridas: {faltantes}"
    )

# Verificar la variable objetivo
if not df["Class"].isin([0, 1]).all():
    raise ValueError("Etiquetas de fraude invalidas.")

if not np.isfinite(df["Time"]).all():
    raise ValueError("Valores de tiempo invalidos.")

# Eliminar registros completamente duplicados
duplicados = df.duplicated().sum()

df = df.drop_duplicates()

print(f"\nDuplicados eliminados: {duplicados:,}")
print(f"Registros finales: {len(df):,}")

# Ordenar cronologicamente
df = df.sort_values("Time").reset_index(drop=True)

# Seleccionar variables predictoras
X = df[variables].copy()

X = X.replace(
    [np.inf, -np.inf],
    np.nan
)

# Variable objetivo
y = df["Class"].astype(int)

# Division cronologica aproximada: 60%, 20%, 20%
# No separar registros con el mismo tiempo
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

# El conjunto de prueba permanece reservado
cantidad_test = int((df["Time"] >= corte_2).sum())

print("\n========== DISTRIBUCION ==========")

print(f"Entrenamiento: {len(X_train):,}")
print(f"Validacion: {len(X_val):,}")
print(f"Prueba reservada: {cantidad_test:,}")

print(f"\nFraudes en entrenamiento: {y_train.sum()}")
print(f"Fraudes en validacion: {y_val.sum()}")

if y_train.nunique() < 2 or y_val.nunique() < 2:
    raise ValueError(
        "Entrenamiento y validacion deben contener ambas clases."
    )

# ==========================================
# MODELOS DE MACHINE LEARNING
# ==========================================

modelos = {

    "Dummy Classifier": DummyClassifier(
        strategy="prior"
    ),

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
mejor_puntuacion = -1

# ==========================================
# ENTRENAMIENTO Y EVALUACION
# ==========================================

for nombre, modelo in modelos.items():

    print(f"\nEntrenando: {nombre}", flush=True)

    inicio = time.time()

    pipeline = Pipeline([

        ("imputacion",
         SimpleImputer(strategy="median")),

        ("escalado",
         StandardScaler()),

        ("modelo", modelo)

    ])

    # Entrenar solamente con los datos de entrenamiento
    pipeline.fit(X_train, y_train)

    # Predicciones sobre validacion
    probabilidades = pipeline.predict_proba(
        X_val
    )[:, 1]

    predicciones = (
        probabilidades >= 0.5
    ).astype(int)

    duracion = time.time() - inicio

    # Calcular metricas
    resultado = {

        "Modelo": nombre,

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

        "ROC_AUC": roc_auc_score(
            y_val,
            probabilidades
        ),

        "Average_Precision": average_precision_score(
            y_val,
            probabilidades
        ),

        "Tiempo_segundos": round(duracion, 2)
    }

    resultados.append(resultado)

    # Mostrar resultados individuales
    print(f"Accuracy: {resultado['Accuracy']:.4f}")
    print(f"Precision: {resultado['Precision']:.4f}")
    print(f"Recall: {resultado['Recall']:.4f}")
    print(f"F1-Score: {resultado['F1']:.4f}")
    print(f"ROC-AUC: {resultado['ROC_AUC']:.4f}")

    print(
        f"Average Precision: "
        f"{resultado['Average_Precision']:.4f}"
    )

    print(f"Tiempo: {duracion:.2f} segundos")

    # Seleccionar el mejor candidato
    puntuacion = resultado["Average_Precision"]

    if puntuacion > mejor_puntuacion:

        mejor_puntuacion = puntuacion
        mejor_modelo = pipeline
        mejor_nombre = nombre

# ==========================================
# GUARDAR RESULTADOS
# ==========================================

tabla = pd.DataFrame(resultados)

tabla = tabla.sort_values(
    "Average_Precision",
    ascending=False
)

print("\n========== RESULTADOS DE VALIDACION ==========")

print(tabla.round(4).to_string(index=False))

# Guardar comparacion
tabla.to_csv(
    RUTA_REPORTES / "comparacion_modelos_v2.csv",
    index=False
)

# Guardar el mejor modelo
joblib.dump(
    mejor_modelo,
    RUTA_MODELOS / "modelo_fraude_v2.joblib"
)

print("\n========== MEJOR MODELO ==========")

print(f"Modelo seleccionado: {mejor_nombre}")

print(
    f"Average Precision: "
    f"{mejor_puntuacion:.4f}"
)

print("\nModelo guardado correctamente.")

print(
    "Archivo: models/modelo_fraude_v2.joblib"
)

print(
    "Reporte: reports/comparacion_modelos_v2.csv"
)

print("\nEl conjunto de prueba permanece reservado.")

print("\n========== ENTRENAMIENTO FINALIZADO ==========")
