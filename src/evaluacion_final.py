
import pandas as pd
import numpy as np
import joblib
import json
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    roc_curve,
    precision_recall_curve
)

# ==========================================
# FRAUDLENS AI - EVALUACION FINAL
# ==========================================

# Rutas del proyecto
RUTA_BASE = Path(__file__).resolve().parent.parent

RUTA_DATASET = RUTA_BASE / "data" / "creditcard.csv"

RUTA_MODELOS = RUTA_BASE / "models"
RUTA_REPORTES = RUTA_BASE / "reports"

RUTA_REPORTES.mkdir(exist_ok=True)

print("\n========== FRAUDLENS AI ==========")
print("EVALUACION FINAL DEL MODELO")

# Cargar el modelo seleccionado
modelo = joblib.load(
    RUTA_MODELOS / "modelo_final.joblib"
)

# Cargar la configuracion guardada
with open(
    RUTA_MODELOS / "configuracion_final.json",
    "r",
    encoding="utf-8"
) as archivo:

    configuracion = json.load(archivo)

nombre_modelo = configuracion["modelo"]
umbral = configuracion["umbral"]
variables = configuracion["variables"]
corte_prueba = configuracion["corte_prueba"]

print(f"\nModelo seleccionado: {nombre_modelo}")
print(f"Umbral de deteccion: {umbral:.17g}")

# ==========================================
# PREPARACION DE DATOS DE PRUEBA
# ==========================================

df = pd.read_csv(RUTA_DATASET)

df = df.drop_duplicates()

df = df.sort_values("Time").reset_index(drop=True)

# Verificar que se mantiene la division original
corte_actual = df["Time"].iloc[int(len(df) * 0.80)]

if corte_actual != corte_prueba:
    raise ValueError(
        "La division del dataset no coincide "
        "con la configuracion del entrenamiento."
    )

# Seleccionar solamente las transacciones reservadas
prueba = df[df["Time"] >= corte_prueba].copy()

X_test = prueba[variables].replace(
    [np.inf, -np.inf],
    np.nan
)

y_test = prueba["Class"].astype(int)

if y_test.nunique() < 2:
    raise ValueError(
        "El conjunto de prueba necesita ambas clases."
    )

print("\n========== DATOS DE PRUEBA ==========")

print(f"Transacciones evaluadas: {len(prueba):,}")

print(f"Transacciones fraudulentas: {y_test.sum()}")

print(
    f"Transacciones legitimas: "
    f"{len(y_test) - y_test.sum():,}"
)

# ==========================================
# PREDICCIONES DEL MODELO
# ==========================================

probabilidades = modelo.predict_proba(
    X_test
)[:, 1]

predicciones = (
    probabilidades >= umbral
).astype(int)

# Matriz de confusion
matriz = confusion_matrix(
    y_test,
    predicciones,
    labels=[0, 1]
)

tn, fp, fn, tp = matriz.ravel()

# ==========================================
# METRICAS FINALES
# ==========================================

resultados = {

    "Modelo": nombre_modelo,

    "Umbral": float(umbral),

    "Transacciones_evaluadas": int(len(y_test)),

    "Accuracy": float(
        accuracy_score(y_test, predicciones)
    ),

    "Precision": float(
        precision_score(
            y_test,
            predicciones,
            zero_division=0
        )
    ),

    "Recall": float(
        recall_score(
            y_test,
            predicciones,
            zero_division=0
        )
    ),

    "F1": float(
        f1_score(
            y_test,
            predicciones,
            zero_division=0
        )
    ),

    "ROC_AUC": float(
        roc_auc_score(y_test, probabilidades)
    ),

    "Average_Precision": float(
        average_precision_score(
            y_test,
            probabilidades
        )
    ),

    "Fraudes_detectados": int(tp),

    "Fraudes_no_detectados": int(fn),

    "Falsas_alertas": int(fp),

    "Legitimas_correctas": int(tn)
}

print("\n========== RESULTADOS FINALES ==========")

print(f"Accuracy: {resultados['Accuracy']:.2%}")
print(f"Precision: {resultados['Precision']:.2%}")
print(f"Recall: {resultados['Recall']:.2%}")
print(f"F1-Score: {resultados['F1']:.2%}")
print(f"ROC-AUC: {resultados['ROC_AUC']:.2%}")

print(
    f"Average Precision: "
    f"{resultados['Average_Precision']:.2%}"
)

print(f"\nFraudes detectados: {tp}")
print(f"Fraudes no detectados: {fn}")
print(f"Falsas alertas: {fp}")
print(f"Legitimas correctas: {tn}")

# ==========================================
# GUARDAR RESULTADOS
# ==========================================

pd.DataFrame([resultados]).to_csv(
    RUTA_REPORTES / "evaluacion_final.csv",
    index=False
)

with open(
    RUTA_REPORTES / "metricas_finales.json",
    "w",
    encoding="utf-8"
) as archivo:

    json.dump(
        resultados,
        archivo,
        indent=4
    )

# Guardar predicciones individuales
reporte = prueba[["Time", "Amount", "Class"]].copy()

reporte["Risk_Score"] = probabilidades
reporte["Prediction"] = predicciones

reporte["Resultado"] = np.select(
    [
        (y_test == 1) & (predicciones == 1),
        (y_test == 0) & (predicciones == 1),
        (y_test == 1) & (predicciones == 0)
    ],
    [
        "Fraude detectado",
        "Falsa alerta",
        "Fraude no detectado"
    ],
    default="Legitima correcta"
)

reporte.to_csv(
    RUTA_REPORTES / "predicciones_finales.csv",
    index=False
)

# ==========================================
# DASHBOARD DE EVALUACION
# ==========================================

plt.style.use("dark_background")

fig, axes = plt.subplots(
    1, 3,
    figsize=(18, 6)
)

fig.suptitle(
    "FraudLens AI | Model Performance",
    fontsize=22,
    fontweight="bold"
)

# 1. Matriz de confusion
sns.heatmap(
    matriz,
    annot=True,
    fmt="d",
    cmap="Blues",
    cbar=False,
    xticklabels=["Sin alerta", "Alerta"],
    yticklabels=["Legitima", "Fraude"],
    ax=axes[0]
)

axes[0].set_title("Matriz de confusion")
axes[0].set_xlabel("Prediccion")
axes[0].set_ylabel("Clase real")

# 2. Curva ROC
fpr, tpr, _ = roc_curve(
    y_test,
    probabilidades
)

axes[1].plot(
    fpr,
    tpr,
    color="#38BDF8",
    linewidth=2,
    label=f"AUC = {resultados['ROC_AUC']:.4f}"
)

axes[1].plot(
    [0, 1],
    [0, 1],
    linestyle="--",
    color="gray"
)

axes[1].set_title("Curva ROC")
axes[1].set_xlabel("Tasa de falsos positivos")
axes[1].set_ylabel("Tasa de verdaderos positivos")
axes[1].legend()

# 3. Curva Precision-Recall
precision, recall, _ = precision_recall_curve(
    y_test,
    probabilidades
)

axes[2].plot(
    recall,
    precision,
    color="#34D399",
    linewidth=2,
    label=(
        f"AP = "
        f"{resultados['Average_Precision']:.4f}"
    )
)

axes[2].axhline(
    y_test.mean(),
    color="gray",
    linestyle="--",
    label="Referencia aleatoria"
)

axes[2].set_title("Curva Precision-Recall")
axes[2].set_xlabel("Recall")
axes[2].set_ylabel("Precision")
axes[2].legend()

# Guardar dashboard
plt.tight_layout(
    rect=[0, 0, 1, 0.92]
)

plt.savefig(
    RUTA_REPORTES / "evaluacion_final.png",
    dpi=300,
    bbox_inches="tight"
)

print("\n========== ARCHIVOS GENERADOS ==========")

print("reports/evaluacion_final.csv")
print("reports/metricas_finales.json")
print("reports/predicciones_finales.csv")
print("reports/evaluacion_final.png")

print("\n========== EVALUACION FINALIZADA ==========")

plt.show()
