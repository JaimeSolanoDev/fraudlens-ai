
import pandas as pd
import numpy as np
import joblib

from pathlib import Path

from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression

from sklearn.ensemble import (
    RandomForestClassifier,
    HistGradientBoostingClassifier
)

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score
)

# Rutas del proyecto
RUTA_BASE = Path(__file__).resolve().parent.parent
RUTA_DATASET = RUTA_BASE / "data" / "dataset_limpio.csv"
RUTA_MODELOS = RUTA_BASE / "models"
RUTA_REPORTES = RUTA_BASE / "reports"

RUTA_MODELOS.mkdir(exist_ok=True)
RUTA_REPORTES.mkdir(exist_ok=True)

# Cargar y ordenar cronologicamente los datos
df = pd.read_csv(RUTA_DATASET)

df["transaction_date"] = pd.to_datetime(
    df["transaction_date"], errors="raise"
)

df = df.sort_values("transaction_date").reset_index(drop=True)

print("\n========== FRAUDLENS AI ==========")
print("ENTRENAMIENTO DE MACHINE LEARNING")
print("VERSION 2.0")

# Variables numericas
numericas = [
    "transaction_amount",
    "is_international",
    "transactions_last_24h",
    "avg_customer_amount",
    "minutes_since_last_transaction",
    "transaction_hour",
    "transaction_day",
    "is_night_transaction",
    "amount_ratio"
]

# Variables categoricas
categoricas = [
    "transaction_type",
    "channel",
    "city",
    "device_type"
]

# Seleccionar caracteristicas y variable objetivo
X = df[numericas + categoricas].copy()

X[numericas] = X[numericas].replace(
    [np.inf, -np.inf], np.nan
)

y = df["is_fraud"].astype(int)

# Division cronologica: 60%, 20%, 20%
limite_train = int(len(df) * 0.60)
limite_val = int(len(df) * 0.80)

X_train = X.iloc[:limite_train]
y_train = y.iloc[:limite_train]

X_val = X.iloc[limite_train:limite_val]
y_val = y.iloc[limite_train:limite_val]

X_test = X.iloc[limite_val:]
y_test = y.iloc[limite_val:]

print("\nDISTRIBUCION DE LOS DATOS")

for nombre, etiquetas in [
    ("Entrenamiento", y_train),
    ("Validacion", y_val),
    ("Prueba", y_test)
]:
    print(
        f"{nombre}: {len(etiquetas)} registros | "
        f"Fraudes: {etiquetas.sum()}"
    )

    if etiquetas.nunique() < 2:
        raise ValueError(
            f"{nombre} no contiene ambas clases."
        )

# Preprocesamiento de variables numericas
pipeline_numerico = Pipeline([
    (
        "imputacion",
        SimpleImputer(strategy="median")
    ),
    (
        "escalado",
        StandardScaler()
    )
])

# Preprocesamiento de variables categoricas
pipeline_categorico = Pipeline([
    (
        "imputacion",
        SimpleImputer(strategy="most_frequent")
    ),
    (
        "codificacion",
        OneHotEncoder(
            handle_unknown="ignore",
            sparse_output=False
        )
    )
])

# Unir los dos tipos de preprocesamiento
preprocesador = ColumnTransformer([
    (
        "numericas",
        pipeline_numerico,
        numericas
    ),
    (
        "categoricas",
        pipeline_categorico,
        categoricas
    )
])

# Modelos de Machine Learning
modelos = {

    "Dummy Classifier": DummyClassifier(
        strategy="prior"
    ),

    "Regresion Logistica": LogisticRegression(
        max_iter=2000,
        class_weight="balanced",
        random_state=42
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        max_depth=8,
        min_samples_leaf=5,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    ),

    "Gradient Boosting": HistGradientBoostingClassifier(
        max_iter=150,
        learning_rate=0.05,
        max_depth=4,
        min_samples_leaf=20,
        l2_regularization=1.0,
        class_weight="balanced",
        random_state=42
    )
}

# Almacenar resultados
resultados = []

mejor_modelo = None
mejor_nombre = None
mejor_puntuacion = -1

# Entrenar y comparar los cuatro modelos
for nombre, modelo in modelos.items():

    print(f"\nEntrenando: {nombre}")

    # Cada modelo utiliza su propio preprocesador
    pipeline = Pipeline([
        (
            "preprocesamiento",
            clone(preprocesador)
        ),
        (
            "modelo",
            modelo
        )
    ])

    # Entrenar el modelo
    pipeline.fit(X_train, y_train)

    # Realizar predicciones sobre validacion
    predicciones = pipeline.predict(X_val)

    probabilidades = pipeline.predict_proba(
        X_val
    )[:, 1]

    # Calcular metricas de rendimiento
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
        )
    }

    resultados.append(resultado)

    # Mostrar resultados individuales
    print(
        f"Accuracy: "
        f"{resultado['Accuracy']:.4f}"
    )

    print(
        f"Precision: "
        f"{resultado['Precision']:.4f}"
    )

    print(
        f"Recall: "
        f"{resultado['Recall']:.4f}"
    )

    print(
        f"F1-Score: "
        f"{resultado['F1']:.4f}"
    )

    print(
        f"ROC-AUC: "
        f"{resultado['ROC_AUC']:.4f}"
    )

    print(
        f"Average Precision: "
        f"{resultado['Average_Precision']:.4f}"
    )

    # Seleccionar el mejor candidato
    puntuacion = resultado["Average_Precision"]

    if puntuacion > mejor_puntuacion:

        mejor_puntuacion = puntuacion
        mejor_nombre = nombre
        mejor_modelo = pipeline

# Crear tabla comparativa
tabla = pd.DataFrame(resultados)

tabla = tabla.sort_values(
    "Average_Precision",
    ascending=False
)

print("\n========== RESULTADOS DE VALIDACION ==========")

print(
    tabla.round(4).to_string(index=False)
)

# Exportar resultados
tabla.to_csv(
    RUTA_REPORTES / "comparacion_modelos.csv",
    index=False
)

# Guardar el mejor modelo
joblib.dump(
    mejor_modelo,
    RUTA_MODELOS / "modelo_candidato.joblib"
)

# Mostrar el modelo seleccionado
print("\n========== MODELO SELECCIONADO ==========")

print(f"Mejor candidato: {mejor_nombre}")

print(
    f"Average Precision: "
    f"{mejor_puntuacion:.4f}"
)

print("\nModelo candidato guardado correctamente.")

print(
    "Resultados guardados en "
    "reports/comparacion_modelos.csv"
)

print(
    "El conjunto de prueba queda reservado."
)

print("\n========== ENTRENAMIENTO FINALIZADO ==========")
