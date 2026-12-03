
import streamlit as st
import pandas as pd
import plotly.express as px
import json

from pathlib import Path
from src.prediccion import mostrar_prediccion

# ==========================================
# FRAUDLENS AI - APLICACION WEB V2.1
# ==========================================

st.set_page_config(
    page_title="FraudLens AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Rutas del proyecto
RUTA_BASE = Path(__file__).resolve().parent
RUTA_REPORTES = RUTA_BASE / "reports"

# ==========================================
# ESTILOS VISUALES
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #0B1120;
    color: #F1F5F9;
}

[data-testid="stSidebar"] {
    background-color: #111827;
}

[data-testid="stMetric"] {
    background-color: #172337;
    border: 1px solid #263449;
    padding: 20px;
    border-radius: 12px;
}

[data-testid="stMetricLabel"] {
    color: #94A3B8;
}

[data-testid="stMetricValue"] {
    color: #38BDF8;
}

h1, h2, h3 {
    color: #F1F5F9;
}

.hero {
    background: linear-gradient(
        120deg, #102B40, #172337
    );
    padding: 30px;
    border-radius: 15px;
    border: 1px solid #263449;
    margin-bottom: 25px;
}

.hero h1 {
    color: #38BDF8;
    margin-bottom: 5px;
}

.hero p {
    color: #CBD5E1;
}

.stDownloadButton button {
    border-radius: 8px;
    border: 1px solid #38BDF8;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# CARGAR RESULTADOS
# ==========================================

@st.cache_data
def cargar_resultados():

    with open(
        RUTA_REPORTES / "metricas_finales.json",
        "r",
        encoding="utf-8"
    ) as archivo:

        metricas = json.load(archivo)

    predicciones = pd.read_csv(
        RUTA_REPORTES / "predicciones_finales.csv"
    )

    modelos = pd.read_csv(
        RUTA_REPORTES / "comparacion_optimizada.csv"
    )

    return metricas, predicciones, modelos


try:
    metricas, df, modelos = cargar_resultados()

except FileNotFoundError:

    st.error(
        "No se encontraron los reportes. "
        "Ejecuta primero src/evaluacion_final.py."
    )

    st.stop()


# Configuracion visual de las graficas
def personalizar_grafica(fig):

    fig.update_layout(
        paper_bgcolor="#0B1120",
        plot_bgcolor="#0B1120",
        font_color="#F1F5F9"
    )

    return fig


# Formato de moneda colombiana
def formato_cop(valor):

    return "$" + f"{valor:,.0f}".replace(",", ".")


# ==========================================
# MENU LATERAL
# ==========================================

with st.sidebar:

    st.title("🛡️ FraudLens AI")

    st.caption("Financial Risk Intelligence")

    st.divider()

    st.markdown("### NAVEGACIÓN")

    pagina = st.radio(
        "Selecciona un módulo",
        [
            "Dashboard",
            "Alertas",
            "Modelos IA",
            "Analizar transacciones",
            "Simulador financiero"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### INFORMACIÓN")

    st.write("Versión: 2.1")

    st.write(
        f"Modelo: {metricas['Modelo']}"
    )

    st.caption(
        "Prototipo experimental de Machine Learning"
    )

    st.divider()

    st.caption(
        "Developed by Jaime Andrés Solano Blanco"
    )


# ==========================================
# PAGINA 1 - DASHBOARD
# ==========================================

if pagina == "Dashboard":

    st.markdown("""
    <div class="hero">
        <h1>FraudLens AI</h1>
        <p>Financial Risk Intelligence Platform</p>
        <p>Análisis de transacciones y detección
        de posibles fraudes mediante Machine Learning.</p>
    </div>
    """, unsafe_allow_html=True)

    st.caption(
        "Resultados históricos del conjunto de prueba."
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Transacciones evaluadas",
        f"{metricas['Transacciones_evaluadas']:,}"
    )

    c2.metric(
        "Fraudes detectados",
        metricas["Fraudes_detectados"]
    )

    c3.metric(
        "Precisión",
        f"{metricas['Precision']:.2%}"
    )

    c4.metric(
        "Falsas alertas",
        metricas["Falsas_alertas"]
    )

    st.divider()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Accuracy",
        f"{metricas['Accuracy']:.2%}"
    )

    c2.metric(
        "Recall",
        f"{metricas['Recall']:.2%}"
    )

    c3.metric(
        "F1-Score",
        f"{metricas['F1']:.2%}"
    )

    c4.metric(
        "ROC-AUC",
        f"{metricas['ROC_AUC']:.2%}"
    )

    st.divider()

    izquierda, derecha = st.columns(2)

    with izquierda:

        st.subheader("Detección de fraudes")

        datos = pd.DataFrame({

            "Estado": [
                "Detectados",
                "No detectados"
            ],

            "Cantidad": [
                metricas["Fraudes_detectados"],
                metricas["Fraudes_no_detectados"]
            ]
        })

        fig = px.pie(
            datos,
            names="Estado",
            values="Cantidad",
            hole=0.65,
            color="Estado",
            color_discrete_map={
                "Detectados": "#34D399",
                "No detectados": "#F43F5E"
            },
            template="plotly_dark"
        )

        st.plotly_chart(
            personalizar_grafica(fig),
            width="stretch"
        )

    with derecha:

        st.subheader("Rendimiento del modelo")

        indicadores = pd.DataFrame({

            "Métrica": [
                "Precision",
                "Recall",
                "F1-Score",
                "ROC-AUC"
            ],

            "Valor": [
                metricas["Precision"] * 100,
                metricas["Recall"] * 100,
                metricas["F1"] * 100,
                metricas["ROC_AUC"] * 100
            ]
        })

        fig = px.bar(
            indicadores,
            x="Métrica",
            y="Valor",
            text_auto=".2f",
            template="plotly_dark"
        )

        fig.update_traces(
            marker_color="#38BDF8"
        )

        fig.update_layout(
            yaxis_range=[0, 105],
            yaxis_title="Porcentaje"
        )

        st.plotly_chart(
            personalizar_grafica(fig),
            width="stretch"
        )

    st.subheader("Resultados de las transacciones")

    resumen = (
        df["Resultado"]
        .value_counts()
        .rename("Cantidad")
        .reset_index()
    )

    st.dataframe(
        resumen,
        width="stretch",
        hide_index=True
    )

    st.caption(
        "Evaluación experimental sobre datos históricos."
    )


# ==========================================
# PAGINA 2 - CENTRO DE ALERTAS
# ==========================================

elif pagina == "Alertas":

    st.title("Centro de alertas")

    st.caption(
        "Consulta de las predicciones históricas."
    )

    alertas = df[df["Prediction"] == 1]

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Total de alertas",
        len(alertas)
    )

    c2.metric(
        "Fraudes detectados",
        metricas["Fraudes_detectados"]
    )

    c3.metric(
        "Falsas alertas",
        metricas["Falsas_alertas"]
    )

    st.divider()

    filtro = st.selectbox(
        "Filtrar transacciones",
        [
            "Todas las alertas",
            "Fraude detectado",
            "Falsa alerta",
            "Fraude no detectado",
            "Todas las transacciones"
        ]
    )

    if filtro == "Todas las alertas":

        tabla = alertas.copy()

    elif filtro == "Todas las transacciones":

        tabla = df.copy()

    else:

        tabla = df[
            df["Resultado"] == filtro
        ].copy()

    tabla = tabla.sort_values(
        "Risk_Score",
        ascending=False
    )

    limite = st.selectbox(
        "Registros visibles",
        [25, 50, 100, 500, 1000]
    )

    st.dataframe(
        tabla.head(limite),
        width="stretch",
        hide_index=True
    )

    st.caption(
        f"Registros encontrados: {len(tabla):,}"
    )

    st.download_button(
        "Descargar reporte filtrado",
        data=tabla.to_csv(index=False).encode("utf-8"),
        file_name="reporte_fraudlens.csv",
        mime="text/csv"
    )

    st.info(
        "Risk_Score es una puntuación del modelo, "
        "no una probabilidad de fraude calibrada."
    )


# ==========================================
# PAGINA 3 - MODELOS DE INTELIGENCIA ARTIFICIAL
# ==========================================

elif pagina == "Modelos IA":

    st.title("Machine Learning Lab")

    st.write(
        f"Modelo seleccionado: **{metricas['Modelo']}**"
    )

    st.write(
        f"Umbral utilizado: "
        f"{metricas['Umbral']:.17g}"
    )

    st.divider()

    st.subheader("Comparación de modelos en validación")

    st.dataframe(
        modelos,
        width="stretch",
        hide_index=True
    )

    st.subheader("Evaluación final")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Accuracy",
        f"{metricas['Accuracy']:.2%}"
    )

    c2.metric(
        "F1-Score",
        f"{metricas['F1']:.2%}"
    )

    c3.metric(
        "Average Precision",
        f"{metricas['Average_Precision']:.2%}"
    )

    imagen = (
        RUTA_REPORTES / "evaluacion_final.png"
    )

    if imagen.exists():

        st.image(
            str(imagen),
            width="stretch"
        )

    st.info(
        "El modelo fue evaluado con transacciones "
        "reservadas del dataset histórico de Kaggle. "
        "No está validado para producción bancaria."
    )


# ==========================================
# PAGINA 4 - ANALIZADOR DE TRANSACCIONES
# ==========================================

elif pagina == "Analizar transacciones":

    mostrar_prediccion()


# ==========================================
# PAGINA 5 - SIMULADOR FINANCIERO
# ==========================================

elif pagina == "Simulador financiero":

    st.title("Simulador de impacto económico")

    st.write(
        "Estima el costo de los fraudes omitidos "
        "y la revisión de alertas."
    )

    st.caption(
        "Escenario hipotético expresado en COP."
    )

    izquierda, derecha = st.columns(2)

    with izquierda:

        costo_fraude = st.number_input(
            "Pérdida estimada por fraude (COP)",
            min_value=0,
            value=250000,
            step=10000
        )

    with derecha:

        costo_revision = st.number_input(
            "Costo de revisar una alerta (COP)",
            min_value=0,
            value=10000,
            step=1000
        )

    efectividad = st.slider(
        "Porcentaje de fraudes detectados que se podrían evitar",
        min_value=0,
        max_value=100,
        value=80,
        step=5
    ) / 100

    costo_implementacion = st.number_input(
        "Costo adicional del sistema durante el periodo (COP)",
        min_value=0,
        value=0,
        step=100000
    )

    tp = metricas["Fraudes_detectados"]
    fn = metricas["Fraudes_no_detectados"]
    fp = metricas["Falsas_alertas"]

    total_alertas = tp + fp

    perdida_sin_sistema = (
        (tp + fn) * costo_fraude
    )

    perdida_residual = (
        fn + tp * (1 - efectividad)
    ) * costo_fraude

    costo_revision_total = (
        total_alertas * costo_revision
    )

    costo_con_sistema = (
        perdida_residual
        + costo_revision_total
        + costo_implementacion
    )

    beneficio = (
        perdida_sin_sistema - costo_con_sistema
    )

    ahorro_porcentual = (
        beneficio / perdida_sin_sistema * 100
        if perdida_sin_sistema > 0 else 0
    )

    st.divider()

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Costo sin detección",
        formato_cop(perdida_sin_sistema)
    )

    c2.metric(
        "Costo con detección",
        formato_cop(costo_con_sistema)
    )

    c3.metric(
        "Beneficio hipotético",
        formato_cop(beneficio)
    )

    if perdida_sin_sistema > 0:

        st.metric(
            "Reducción estimada de costos",
            f"{ahorro_porcentual:.2f}%"
        )

    datos = pd.DataFrame({

        "Escenario": [
            "Sin detección",
            "Con detección"
        ],

        "Costo": [
            perdida_sin_sistema,
            costo_con_sistema
        ]
    })

    fig = px.bar(
        datos,
        x="Escenario",
        y="Costo",
        color="Escenario",
        color_discrete_sequence=[
            "#F43F5E",
            "#34D399"
        ],
        template="plotly_dark"
    )

    fig.update_layout(
        showlegend=False,
        yaxis_title="Costo estimado (COP)"
    )

    st.plotly_chart(
        personalizar_grafica(fig),
        width="stretch"
    )

    if beneficio > 0:

        st.success(
            "El escenario presenta un beneficio "
            "económico potencial."
        )

    else:

        st.warning(
            "El escenario no presenta un ahorro positivo."
        )

    st.caption(
        "Los costos y la efectividad de prevención son "
        "supuestos modificables. Los resultados no "
        "representan ahorros bancarios comprobados."
    )


# ==========================================
# PIE DE PAGINA
# ==========================================

st.divider()

st.caption(
    "FraudLens AI | Jaime Andrés Solano Blanco | 2026"
    " | Experimental AI Project"
)
