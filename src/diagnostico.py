
import pandas as pd
from pathlib import Path

# Ubicacion del dataset
RUTA_BASE = Path(__file__).resolve().parent.parent
RUTA_DATASET = RUTA_BASE / "data" / "dataset_banco_seguro.xlsx"

# Cargar la base de datos
df = pd.read_excel(RUTA_DATASET)

# Informacion general
print("\n========== FRAUDLENS AI ==========")
print("DIAGNOSTICO INICIAL DEL DATASET")

print("\n1. DIMENSIONES DEL DATASET")
print(f"Registros: {df.shape[0]}")
print(f"Columnas: {df.shape[1]}")

# Mostrar las primeras transacciones
print("\n2. PRIMEROS REGISTROS")
print(df.head())

# Identificar tipos de datos
print("\n3. TIPOS DE DATOS")
print(df.dtypes)

# Detectar valores faltantes
print("\n4. VALORES FALTANTES")
print(df.isnull().sum())
print(f"Total de faltantes: {df.isnull().sum().sum()}")

# Detectar registros duplicados
print("\n5. REGISTROS DUPLICADOS")
print(df.duplicated().sum())

# Analizar la distribucion del fraude
print("\n6. DISTRIBUCION DE TRANSACCIONES")
print(df["is_fraud"].value_counts())

print("\n7. DISTRIBUCION PORCENTUAL")
print(df["is_fraud"].value_counts(normalize=True) * 100)

# Estadisticas descriptivas
print("\n8. ESTADISTICAS DESCRIPTIVAS")
print(df.describe())

print("\n========== DIAGNOSTICO FINALIZADO ==========")
