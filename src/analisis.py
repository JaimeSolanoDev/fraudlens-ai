
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Rutas del proyecto
RUTA_BASE = Path(__file__).resolve().parent.parent
RUTA_DATASET = RUTA_BASE / "data" / "dataset_limpio.csv"
RUTA_REPORTES = RUTA_BASE / "reports"

RUTA_REPORTES.mkdir(exist_ok=True)

# Cargar datos limpios
df = pd.read_csv(RUTA_DATASET)

# Configuracion visual
plt.style.use("dark_background")
sns.set_palette(["#38BDF8", "#F43F5E"])

print("\n========== FRAUDLENS AI ==========")
print("ANALISIS EXPLORATORIO DE DATOS")

# Crear dashboard de analisis
fig, axes = plt.subplots(2, 3, figsize=(19, 11))

fig.suptitle(
    "FraudLens AI | Financial Risk Analytics",
    fontsize=23,
    fontweight="bold"
)

# 1. Distribucion de transacciones
conteo = df["is_fraud"].value_counts().reindex(
    [0, 1], fill_value=0
)

axes[0, 0].pie(
    conteo,
    labels=["Legitimas", "Fraude"],
    autopct="%1.2f%%",
    colors=["#38BDF8", "#F43F5E"],
    startangle=90
)
axes[0, 0].set_title("Distribucion de transacciones")

# 2. Fraudes por ciudad
fraudes = df[df["is_fraud"] == 1]

fraudes["city"].value_counts().plot(
    kind="bar",
    ax=axes[0, 1],
    color="#F43F5E"
)
axes[0, 1].set_title("Fraudes por ciudad")
axes[0, 1].tick_params(axis="x", rotation=30)

# 3. Fraudes por canal
fraudes["channel"].value_counts().plot(
    kind="bar",
    ax=axes[0, 2],
    color="#A78BFA"
)
axes[0, 2].set_title("Fraudes por canal")
axes[0, 2].tick_params(axis="x", rotation=25)

# 4. Fraudes por hora
fraudes["transaction_hour"].value_counts().reindex(
    range(24), fill_value=0
).plot(
    kind="line",
    marker="o",
    ax=axes[1, 0],
    color="#F43F5E"
)
axes[1, 0].set_title("Fraudes por hora del dia")
axes[1, 0].set_xlabel("Hora")
axes[1, 0].set_ylabel("Cantidad de fraudes")

# 5. Comparacion de montos
sns.boxplot(
    data=df,
    x="is_fraud",
    y="transaction_amount",
    ax=axes[1, 1],
    color="#38BDF8"
)
axes[1, 1].set_title("Comparacion de montos")
axes[1, 1].set_xticks([0, 1])
axes[1, 1].set_xticklabels(["Legitimas", "Fraude"])
axes[1, 1].set_xlabel("")
axes[1, 1].set_ylabel("Monto")

# 6. Matriz de correlacion
correlacion = df.select_dtypes(
    include="number"
).corr()

sns.heatmap(
    correlacion,
    cmap="coolwarm",
    center=0,
    annot=False,
    ax=axes[1, 2]
)
axes[1, 2].set_title("Matriz de correlacion")

# Ajustar y guardar dashboard
plt.tight_layout(rect=[0, 0, 1, 0.95])

plt.savefig(
    RUTA_REPORTES / "dashboard_analisis.png",
    dpi=300,
    bbox_inches="tight"
)

print("\nDashboard generado correctamente.")
print("Archivo: reports/dashboard_analisis.png")

# Mostrar resultados adicionales
print("\nTASA DE FRAUDE POR CIUDAD")
print(
    (df.groupby("city")["is_fraud"].mean() * 100)
    .sort_values(ascending=False)
    .round(2)
)

print("\nTASA DE FRAUDE POR CANAL")
print(
    (df.groupby("channel")["is_fraud"].mean() * 100)
    .sort_values(ascending=False)
    .round(2)
)

print("\n========== ANALISIS FINALIZADO ==========")

plt.show()

