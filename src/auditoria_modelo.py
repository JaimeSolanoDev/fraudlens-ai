
import pandas as pd
from pathlib import Path

# Rutas del proyecto
RUTA_BASE = Path(__file__).resolve().parent.parent
RUTA_DATASET = RUTA_BASE / "data" / "dataset_limpio.csv"

# Cargar los datos
df = pd.read_csv(RUTA_DATASET)

df["transaction_date"] = pd.to_datetime(
    df["transaction_date"]
)

df = df.sort_values("transaction_date").reset_index(drop=True)

# Analizar solamente los datos de entrenamiento
# No utilizar el conjunto de prueba
df = df.iloc[:int(len(df) * 0.60)].copy()

print("\n========== FRAUDLENS AI ==========")
print("AUDITORIA DE CALIDAD PREDICTIVA")

# Separar transacciones por clase
legitimas = df[df["is_fraud"] == 0]
fraudes = df[df["is_fraud"] == 1]

print(f"\nTransacciones legitimas: {len(legitimas)}")
print(f"Transacciones fraudulentas: {len(fraudes)}")

# Comparar variables numericas
variables = [
    "transaction_amount",
    "avg_customer_amount",
    "amount_ratio",
    "transactions_last_24h",
    "minutes_since_last_transaction",
    "transaction_hour"
]

comparacion = pd.DataFrame({
    "Legitimas": legitimas[variables].median(),
    "Fraudes": fraudes[variables].median()
})

print("\nCOMPARACION DE MEDIANAS")
print(comparacion.round(2))

# Analizar tasas de fraude por categoria
categorias = [
    "city",
    "channel",
    "device_type",
    "transaction_type",
    "is_international",
    "is_night_transaction"
]

for columna in categorias:

    tabla = df.groupby(columna)["is_fraud"].agg(
        Transacciones="count",
        Fraudes="sum",
        Tasa="mean"
    )

    tabla["Tasa"] = tabla["Tasa"] * 100

    print(f"\nANALISIS DE: {columna}")
    print(tabla.round(2))

# Correlacion de variables numericas con el fraude
correlaciones = df.select_dtypes(
    include="number"
).corr()["is_fraud"]

correlaciones = correlaciones.drop("is_fraud")

print("\nCORRELACIONES CON EL FRAUDE")
print(correlaciones.sort_values(ascending=False))

print("\n========== AUDITORIA FINALIZADA ==========")
