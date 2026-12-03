
import pandas as pd
from pathlib import Path

# Rutas del proyecto
RUTA_BASE = Path(__file__).resolve().parent.parent
RUTA_DATASET = RUTA_BASE / "data" / "dataset_banco_seguro.xlsx"
RUTA_SALIDA = RUTA_BASE / "data" / "dataset_limpio.csv"

# Cargar los datos originales
df = pd.read_excel(RUTA_DATASET)

print("\n========== FRAUDLENS AI ==========")
print("PREPROCESAMIENTO DE DATOS")

print(f"\nRegistros originales: {len(df)}")

# Eliminar registros completamente duplicados
df = df.drop_duplicates()

# Eliminar columnas de indice innecesarias
df = df.loc[:, ~df.columns.str.startswith("Unnamed")]

# Convertir fechas al formato correcto
df["transaction_date"] = pd.to_datetime(
    df["transaction_date"], errors="coerce"
)

# Identificar valores faltantes
print("\nValores faltantes antes de la limpieza:")
print(df.isnull().sum())

# Conservar registros con informacion categorica desconocida
df["city"] = df["city"].fillna("Desconocida")
df["device_type"] = df["device_type"].fillna("Desconocido")

# Crear nuevas variables a partir de la fecha
df["transaction_hour"] = df["transaction_date"].dt.hour
df["transaction_day"] = df["transaction_date"].dt.dayofweek
df["transaction_month"] = df["transaction_date"].dt.month

# Identificar transacciones realizadas de madrugada
df["is_night_transaction"] = (
    df["transaction_hour"].between(0, 5)
).astype(int)

# Comparar el monto con el promedio habitual del cliente
df["amount_ratio"] = (
    df["transaction_amount"]
    / df["avg_customer_amount"].replace(0, float("nan"))
)

# Mostrar resultados finales
print("\nValores faltantes despues de la limpieza:")
print(df.isnull().sum())

print(f"\nRegistros finales: {len(df)}")
print(f"Columnas finales: {df.shape[1]}")

print("\nNuevas variables creadas:")
print(df[[
    "transaction_hour",
    "transaction_day",
    "transaction_month",
    "is_night_transaction",
    "amount_ratio"
]].head())

# Guardar el nuevo dataset sin modificar el original
df.to_csv(RUTA_SALIDA, index=False)

print(f"\nDataset guardado en: {RUTA_SALIDA}")
print("\n========== PROCESO FINALIZADO ==========")
