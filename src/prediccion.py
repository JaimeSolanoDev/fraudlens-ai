
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import joblib
import json

from pathlib import Path

# Rutas del proyecto
RUTA_BASE = Path(__file__).resolve().parent.parent
RUTA_MODELOS = RUTA_BASE / "models"


# Cargar modelo y configuracion
@st.cache_resource
def cargar_modelo():

    modelo = joblib.load(
        RUTA_MODELOS / "modelo_final.joblib"
    )

    with open(
        RUTA_MODELOS / "configuracion_final.json",
        "r",
        encoding="utf-8"
    ) as archivo:

        configuracion = json.load(archivo)

    return modelo, configuracion


# Modulo de prediccion
def mostrar_prediccion():

    st.title("Analizador inteligente de transacciones")

    st.write(
        "Carga un archivo CSV para identificar "
        "transacciones potencialmente sospechosas."
    )

    st.caption(
        "Prototipo experimental. Las alertas "
        "requieren revision humana."
    )

    try:
        modelo, configuracion = cargar_modelo()

    except FileNotFoundError:
        st.error("No se encontro el modelo entrenado.")
        return

    variables = configuracion["variables"]
    umbral = configuracion["umbral"]

    st.write(
        f"Modelo activo: **{configuracion['modelo']}**"
    )

    # Cargar archivo
    archivo = st.file_uploader(
        "Selecciona un archivo CSV",
        type=["csv"]
    )

    with st.expander("Formato requerido"):

        st.code(", ".join(variables))

        st.warning(
            "Las variables V1 a V28 deben proceder "
            "de la misma transformacion utilizada "
            "en el entrenamiento."
        )

    if archivo is None:
        return

    try:
        df = pd.read_csv(archivo)

    except Exception:
        st.error("No fue posible leer el archivo.")
        return

    if df.empty:
        st.warning("El archivo esta vacio.")
        return

    if len(df) > 50000:
        st.error("Limite de 50.000 transacciones.")
        return

    # Verificar columnas
    faltantes = [
        columna for columna in variables
        if columna not in df.columns
    ]

    if faltantes:
        st.error("Faltan columnas requeridas:")
        st.write(faltantes)
        return

    # Preparar datos
    X = df[variables].copy()

    X = X.apply(
        pd.to_numeric,
        errors="coerce"
    )

    if not np.isfinite(
        X.to_numpy(dtype=float)
    ).all():

        st.error(
            "Existen valores faltantes o invalidos."
        )
        return

    if (X["Amount"] < 0).any():
        st.error("Existen montos negativos.")
        return

    # Generar predicciones
    with st.spinner("Analizando transacciones..."):

        puntuaciones = modelo.predict_proba(X)[:, 1]

        predicciones = (
            puntuaciones >= umbral
        ).astype(int)

    # Crear resultados
    resultados = pd.DataFrame({

        "Transaccion": np.arange(1, len(df) + 1),

        "Amount": X["Amount"].to_numpy(),

        "Risk_Score": puntuaciones,

        "Prediction": predicciones

    })

    resultados["Estado"] = np.where(
        predicciones == 1,
        "Sospechosa",
        "Sin alerta"
    )

    # Indicadores
    total = len(resultados)
    sospechosas = int(predicciones.sum())
    sin_alerta = total - sospechosas

    st.divider()
    st.subheader("Resultados del analisis")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Transacciones", f"{total:,}")

    c2.metric("Sin alerta", f"{sin_alerta:,}")

    c3.metric("Sospechosas", f"{sospechosas:,}")

    c4.metric(
        "Tasa de alertas",
        f"{sospechosas / total:.2%}"
    )

    # Grafica interactiva
    datos = pd.DataFrame({

        "Estado": ["Sin alerta", "Sospechosa"],

        "Cantidad": [sin_alerta, sospechosas]

    })

    fig = px.pie(
        datos,
        names="Estado",
        values="Cantidad",
        hole=0.65,
        color="Estado",
        color_discrete_map={
            "Sin alerta": "#34D399",
            "Sospechosa": "#F43F5E"
        },
        template="plotly_dark"
    )

    fig.update_layout(
        paper_bgcolor="#0B1120",
        plot_bgcolor="#0B1120"
    )

    st.plotly_chart(fig, width="stretch")

    # Filtrar transacciones
    st.subheader("Detalle de transacciones")

    filtro = st.selectbox(
        "Filtrar resultados",
        ["Todas", "Sospechosa", "Sin alerta"]
    )

    if filtro == "Todas":
        tabla = resultados

    else:
        tabla = resultados[
            resultados["Estado"] == filtro
        ]

    tabla = tabla.sort_values(
        "Risk_Score",
        ascending=False
    )

    st.dataframe(
        tabla,
        width="stretch",
        hide_index=True,
        column_config={
            "Risk_Score": st.column_config.NumberColumn(
                "Puntuacion del modelo",
                format="%.15f"
            )
        }
    )

    # Descargar resultados
    st.download_button(
        "Descargar resultados CSV",
        data=tabla.to_csv(index=False).encode("utf-8"),
        file_name="fraudlens_predicciones.csv",
        mime="text/csv"
    )

    st.caption(f"Umbral utilizado: {umbral:.17g}")

    st.info(
        "Una transaccion sin alerta no garantiza "
        "que sea legitima. Risk_Score no representa "
        "una probabilidad de fraude calibrada."
    )
