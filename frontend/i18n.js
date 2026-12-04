'use strict';
// Presentation-only translation. Never change API values or user data.
const FL_TRANSLATIONS = {
  "Menú ☰": {
    "en": "Menu ☰",
    "es": "Menú ☰"
  },
  "Overview": {
    "en": "Overview",
    "es": "Resumen"
  },
  "Scanner": {
    "en": "Scanner",
    "es": "Escáner"
  },
  "Alertas": {
    "en": "Alerts",
    "es": "Alertas"
  },
  "Impacto": {
    "en": "Impact",
    "es": "Impacto"
  },
  "Conectando": {
    "en": "Connecting",
    "es": "Conectando"
  },
  "Inteligencia financiera diseñada para identificar patrones, priorizar alertas y convertir datos en decisiones más informadas.": {
    "en": "Financial intelligence designed to identify patterns, prioritize alerts and turn data into better-informed decisions.",
    "es": "Inteligencia financiera diseñada para identificar patrones, priorizar alertas y convertir datos en decisiones más informadas."
  },
  "Explorar plataforma": {
    "en": "Explore platform",
    "es": "Explorar plataforma"
  },
  "Analizar transacciones": {
    "en": "Analyze transactions",
    "es": "Analizar transacciones"
  },
  "EDICIÓN 03.5": {
    "en": "EDITION 03.5",
    "es": "EDICIÓN 03.5"
  },
  "PROTOTIPO LOCAL": {
    "en": "LOCAL PROTOTYPE",
    "es": "PROTOTIPO LOCAL"
  },
  "Inteligencia en": {
    "en": "Intelligence in",
    "es": "Inteligencia en"
  },
  "perspectiva.": {
    "en": "perspective.",
    "es": "perspectiva."
  },
  "Resultados del conjunto reservado de prueba de Kaggle, no monitoreo en vivo.": {
    "en": "Results from the held-out Kaggle test set, not live monitoring.",
    "es": "Resultados del conjunto reservado de prueba de Kaggle, no monitoreo en vivo."
  },
  "EVALUACIÓN HISTÓRICA": {
    "en": "HISTORICAL EVALUATION",
    "es": "EVALUACIÓN HISTÓRICA"
  },
  "TRANSACCIONES": {
    "en": "TRANSACTIONS",
    "es": "TRANSACCIONES"
  },
  "PRECISIÓN": {
    "en": "PRECISION",
    "es": "PRECISIÓN"
  },
  "FRAUDES DETECTADOS": {
    "en": "FRAUD CASES DETECTED",
    "es": "FRAUDES DETECTADOS"
  },
  "FALSAS ALERTAS": {
    "en": "FALSE ALERTS",
    "es": "FALSAS ALERTAS"
  },
  "Capacidad de detección": {
    "en": "Detection performance",
    "es": "Capacidad de detección"
  },
  "Detectados": {
    "en": "Detected",
    "es": "Detectados"
  },
  "Omitidos": {
    "en": "Missed",
    "es": "Omitidos"
  },
  "Las operaciones sin alerta no están garantizadas como legítimas.": {
    "en": "Transactions without alerts are not guaranteed to be legitimate.",
    "es": "Las operaciones sin alerta no están garantizadas como legítimas."
  },
  "Rendimiento del modelo": {
    "en": "Model performance",
    "es": "Rendimiento del modelo"
  },
  "De datos a": {
    "en": "From data to",
    "es": "De datos a"
  },
  "señales.": {
    "en": "signals.",
    "es": "señales."
  },
  "Carga un CSV compatible con la transformación original V1–V28 del modelo. No uses datos bancarios confidenciales.": {
    "en": "Upload a CSV compatible with the model's original V1–V28 transformation. Do not use confidential banking data.",
    "es": "Carga un CSV compatible con la transformación original V1–V28 del modelo. No uses datos bancarios confidenciales."
  },
  "INFERENCIA LOCAL": {
    "en": "LOCAL INFERENCE",
    "es": "INFERENCIA LOCAL"
  },
  "Selecciona o arrastra tu CSV": {
    "en": "Select or drag your CSV",
    "es": "Selecciona o arrastra tu CSV"
  },
  "Hasta 50.000 filas / 24 MB": {
    "en": "Up to 50,000 rows / 24 MB",
    "es": "Hasta 50.000 filas / 24 MB"
  },
  "Ejecutar análisis": {
    "en": "Run analysis",
    "es": "Ejecutar análisis"
  },
  "INFERENCIA / EN CURSO": {
    "en": "INFERENCE / IN PROGRESS",
    "es": "INFERENCIA / EN CURSO"
  },
  "Analizando señales.": {
    "en": "Analyzing signals.",
    "es": "Analizando señales."
  },
  "Esperando respuesta del modelo local.": {
    "en": "Waiting for the local model response.",
    "es": "Esperando respuesta del modelo local."
  },
  "REQUISITOS DEL MODELO": {
    "en": "MODEL REQUIREMENTS",
    "es": "REQUISITOS DEL MODELO"
  },
  "Un esquema compatible.": {
    "en": "A compatible schema.",
    "es": "Un esquema compatible."
  },
  "Variables V1 a V28 y Amount. Los nombres por sí solos no garantizan que los datos correspondan a la transformación original.": {
    "en": "Features V1 to V28 and Amount. Column names alone do not guarantee that data matches the original transformation.",
    "es": "Variables V1 a V28 y Amount. Los nombres por sí solos no garantizan que los datos correspondan a la transformación original."
  },
  "Puntuaciones no calibradas. Las alertas requieren revisión humana. Los archivos se procesan localmente y esta API no los guarda.": {
    "en": "Uncalibrated scores. Alerts require human review. Files are processed locally and are not stored by this API.",
    "es": "Puntuaciones no calibradas. Las alertas requieren revisión humana. Los archivos se procesan localmente y esta API no los guarda."
  },
  "Mapa de puntuaciones": {
    "en": "Score distribution",
    "es": "Mapa de puntuaciones"
  },
  "Escala de barras": {
    "en": "Bar scale",
    "es": "Escala de barras"
  },
  "Logarítmica": {
    "en": "Logarithmic",
    "es": "Logarítmica"
  },
  "Lineal": {
    "en": "Linear",
    "es": "Lineal"
  },
  "Distribución de todas las transacciones del archivo. Selecciona un intervalo para explorar su frecuencia. No modifica los filtros ni el umbral del modelo.": {
    "en": "Distribution of all transactions in the file. Select a bin to explore its frequency. This does not change filters or the model threshold.",
    "es": "Distribución de todas las transacciones del archivo. Selecciona un intervalo para explorar su frecuencia. No modifica los filtros ni el umbral del modelo."
  },
  "Intervalos de puntuación de 0 a 1. La altura logarítmica usa log(1 + cantidad) para mostrar grupos poco frecuentes. Una puntuación no es una probabilidad calibrada de fraude.": {
    "en": "Score intervals from 0 to 1. Logarithmic height uses log(1 + count) to display uncommon groups. A score is not a calibrated fraud probability.",
    "es": "Intervalos de puntuación de 0 a 1. La altura logarítmica usa log(1 + cantidad) para mostrar grupos poco frecuentes. Una puntuación no es una probabilidad calibrada de fraude."
  },
  "Resultados del escáner": {
    "en": "Scanner results",
    "es": "Resultados del escáner"
  },
  "Todas": {
    "en": "All",
    "es": "Todas"
  },
  "Sospechosas": {
    "en": "Suspicious",
    "es": "Sospechosas"
  },
  "Sin alerta": {
    "en": "No alert",
    "es": "Sin alerta"
  },
  "Exportar informe ↓": {
    "en": "Export report ↓",
    "es": "Exportar informe ↓"
  },
  "Selecciona Inspeccionar en cualquier fila para explorar cómo cambia la puntuación al sustituir una característica por su mediana de entrenamiento.": {
    "en": "Select Inspect in any row to explore how the score changes when a feature is replaced by its training median.",
    "es": "Selecciona Inspeccionar en cualquier fila para explorar cómo cambia la puntuación al sustituir una característica por su mediana de entrenamiento."
  },
  "Transacción": {
    "en": "Transaction",
    "es": "Transacción"
  },
  "Monto original": {
    "en": "Original amount",
    "es": "Monto original"
  },
  "Puntuación": {
    "en": "Score",
    "es": "Puntuación"
  },
  "Estado": {
    "en": "Status",
    "es": "Estado"
  },
  "Inspección": {
    "en": "Inspection",
    "es": "Inspección"
  },
  "Anterior": {
    "en": "Previous",
    "es": "Anterior"
  },
  "Siguiente": {
    "en": "Next",
    "es": "Siguiente"
  },
  "Atención donde": {
    "en": "Attention where",
    "es": "Atención donde"
  },
  "importa.": {
    "en": "it matters.",
    "es": "importa."
  },
  "Consulta de predicciones históricas y sus etiquetas de referencia.": {
    "en": "Explore historical predictions and their reference labels.",
    "es": "Consulta de predicciones históricas y sus etiquetas de referencia."
  },
  "Registro de operaciones": {
    "en": "Transaction register",
    "es": "Registro de operaciones"
  },
  "Todas las alertas": {
    "en": "All alerts",
    "es": "Todas las alertas"
  },
  "Fraude detectado": {
    "en": "Detected fraud",
    "es": "Fraude detectado"
  },
  "Falsa alerta": {
    "en": "False alert",
    "es": "Falsa alerta"
  },
  "Fraude no detectado": {
    "en": "Missed fraud",
    "es": "Fraude no detectado"
  },
  "Legitima correcta": {
    "en": "Correctly classified legitimate",
    "es": "Legitima correcta"
  },
  "Todas las transacciones": {
    "en": "All transactions",
    "es": "Todas las transacciones"
  },
  "Resultado": {
    "en": "Outcome",
    "es": "Resultado"
  },
  "Rigor antes de": {
    "en": "Rigor before",
    "es": "Rigor antes de"
  },
  "confianza.": {
    "en": "confidence.",
    "es": "confianza."
  },
  "Comparación en validación y resultados de prueba. El modelo se seleccionó antes de evaluar el conjunto reservado.": {
    "en": "Validation comparison and test results. The model was selected before evaluating the held-out set.",
    "es": "Comparación en validación y resultados de prueba. El modelo se seleccionó antes de evaluar el conjunto reservado."
  },
  "Descargar métricas ↓": {
    "en": "Download metrics ↓",
    "es": "Descargar métricas ↓"
  },
  "MODELO SELECCIONADO": {
    "en": "SELECTED MODEL",
    "es": "MODELO SELECCIONADO"
  },
  "Umbral fijo:": {
    "en": "Fixed threshold:",
    "es": "Umbral fijo:"
  },
  "Matriz de confusión de prueba.": {
    "en": "Test confusion matrix.",
    "es": "Matriz de confusión de prueba."
  },
  "Modelos comparados": {
    "en": "Models compared",
    "es": "Modelos comparados"
  },
  "Modelo": {
    "en": "Model",
    "es": "Modelo"
  },
  "Precisión": {
    "en": "Precision",
    "es": "Precisión"
  },
  "El dataset histórico cubre dos días y no valida el sistema para producción bancaria.": {
    "en": "The historical dataset spans two days and does not validate the system for banking production.",
    "es": "El dataset histórico cubre dos días y no valida el sistema para producción bancaria."
  },
  "Consultar curvas ROC y Precision–Recall": {
    "en": "View ROC and precision–recall curves",
    "es": "Consultar curvas ROC y Precision–Recall"
  },
  "El valor de": {
    "en": "The value of",
    "es": "El valor de"
  },
  "detectar.": {
    "en": "detection.",
    "es": "detectar."
  },
  "Explora un escenario hipotético en COP usando los resultados históricos de prueba.": {
    "en": "Explore a hypothetical scenario in COP using historical test results.",
    "es": "Explora un escenario hipotético en COP usando los resultados históricos de prueba."
  },
  "Exportar escenario ↓": {
    "en": "Export scenario ↓",
    "es": "Exportar escenario ↓"
  },
  "Pérdida estimada por fraude (COP)": {
    "en": "Estimated loss per fraud case (COP)",
    "es": "Pérdida estimada por fraude (COP)"
  },
  "Costo de revisión por alerta (COP)": {
    "en": "Review cost per alert (COP)",
    "es": "Costo de revisión por alerta (COP)"
  },
  "Costo adicional del sistema (COP)": {
    "en": "Additional system cost (COP)",
    "es": "Costo adicional del sistema (COP)"
  },
  "Fraudes detectados que podrían evitarse": {
    "en": "Detected fraud cases that could be prevented",
    "es": "Fraudes detectados que podrían evitarse"
  },
  "BENEFICIO HIPOTÉTICO": {
    "en": "HYPOTHETICAL BENEFIT",
    "es": "BENEFICIO HIPOTÉTICO"
  },
  "Costo sin detección": {
    "en": "Cost without detection",
    "es": "Costo sin detección"
  },
  "Costo con detección": {
    "en": "Cost with detection",
    "es": "Costo con detección"
  },
  "Supuestos editables. No es una estimación de pérdidas reales ni incluye costos que no hayas ingresado.": {
    "en": "Editable assumptions. This is not an estimate of actual losses and excludes costs you have not entered.",
    "es": "Supuestos editables. No es una estimación de pérdidas reales ni incluye costos que no hayas ingresado."
  },
  "Exportar informe": {
    "en": "Export report",
    "es": "Exportar informe"
  },
  "Formato": {
    "en": "Format",
    "es": "Formato"
  },
  "PDF ejecutivo · vista previa": {
    "en": "Executive PDF · preview",
    "es": "PDF ejecutivo · vista previa"
  },
  "Excel · detalle completo": {
    "en": "Excel · full detail",
    "es": "Excel · detalle completo"
  },
  "CSV · datos completos": {
    "en": "CSV · full data",
    "es": "CSV · datos completos"
  },
  "Alcance del informe": {
    "en": "Report scope",
    "es": "Alcance del informe"
  },
  "Todos los resultados filtrados": {
    "en": "All filtered results",
    "es": "Todos los resultados filtrados"
  },
  "Página actual": {
    "en": "Current page",
    "es": "Página actual"
  },
  "Análisis completo": {
    "en": "Full analysis",
    "es": "Análisis completo"
  },
  "PDF: resumen del alcance completo y hasta 200 registros de detalle. Excel y CSV: todos los registros seleccionados.": {
    "en": "PDF: summary of the full scope and up to 200 detailed records. Excel and CSV: all selected records.",
    "es": "PDF: resumen del alcance completo y hasta 200 registros de detalle. Excel y CSV: todos los registros seleccionados."
  },
  "Generar vista previa": {
    "en": "Generate preview",
    "es": "Generar vista previa"
  },
  "Descargar PDF ↓": {
    "en": "Download PDF ↓",
    "es": "Descargar PDF ↓"
  },
  "Anatomía de una señal.": {
    "en": "Anatomy of a signal.",
    "es": "Anatomía de una señal."
  },
  "Cómo leer el resultado": {
    "en": "How to read the result",
    "es": "Cómo leer el resultado"
  },
  "Se sustituye una sola variable por su mediana de entrenamiento, dejando las demás intactas. Una diferencia positiva indica que el valor original elevó la puntuación frente a esa referencia; una negativa, que la redujo.": {
    "en": "One feature is replaced by its training median while all others remain unchanged. A positive difference means the original value increased the score relative to that reference; a negative difference means it lowered the score.",
    "es": "Se sustituye una sola variable por su mediana de entrenamiento, dejando las demás intactas. Una diferencia positiva indica que el valor original elevó la puntuación frente a esa referencia; una negativa, que la redujo."
  },
  "Sensibilidad local": {
    "en": "Local sensitivity",
    "es": "Sensibilidad local"
  },
  "8 principales": {
    "en": "Top 8",
    "es": "8 principales"
  },
  "Todas las variables": {
    "en": "All features",
    "es": "Todas las variables"
  },
  "Eleva puntuación": {
    "en": "Increases score",
    "es": "Eleva puntuación"
  },
  "Reduce puntuación": {
    "en": "Decreases score",
    "es": "Reduce puntuación"
  },
  "Detalle numérico y cambio de alerta": {
    "en": "Numerical details and alert changes",
    "es": "Detalle numérico y cambio de alerta"
  },
  "Variable": {
    "en": "Feature",
    "es": "Variable"
  },
  "Valor original": {
    "en": "Original value",
    "es": "Valor original"
  },
  "Mediana": {
    "en": "Median",
    "es": "Mediana"
  },
  "Score alternativo": {
    "en": "Alternative score",
    "es": "Score alternativo"
  },
  "Diferencia": {
    "en": "Difference",
    "es": "Diferencia"
  },
  "Cambia alerta": {
    "en": "Changes alert",
    "es": "Cambia alerta"
  },
  "Análisis de sensibilidad, no SHAP ni atribución aditiva. Las diferencias no se suman, pueden depender de interacciones y la sustitución puede generar combinaciones poco realistas. V1–V28 son variables anonimizadas: no conocemos su significado bancario. No demuestra causalidad ni confirma fraude.": {
    "en": "Sensitivity analysis, not SHAP or additive attribution. Differences do not add up, can depend on interactions and substitution can produce unrealistic combinations. V1–V28 are anonymized features: their banking meaning is unknown. This does not establish causality or confirm fraud.",
    "es": "Análisis de sensibilidad, no SHAP ni atribución aditiva. Las diferencias no se suman, pueden depender de interacciones y la sustitución puede generar combinaciones poco realistas. V1–V28 son variables anonimizadas: no conocemos su significado bancario. No demuestra causalidad ni confirma fraude."
  },
  "Inteligencia financiera experimental · Graphite Gold": {
    "en": "Experimental financial intelligence · Graphite Gold",
    "es": "Inteligencia financiera experimental · Graphite Gold"
  },
  "Desarrollado por Jaime Andrés Solano Blanco": {
    "en": "Developed by Jaime Andrés Solano Blanco",
    "es": "Desarrollado por Jaime Andrés Solano Blanco"
  },
  "Volver arriba ↑": {
    "en": "Back to top ↑",
    "es": "Volver arriba ↑"
  },
  "Activa JavaScript para utilizar la aplicación.": {
    "en": "Enable JavaScript to use the application.",
    "es": "Activa JavaScript para utilizar la aplicación."
  },
  "Prototipo experimental de inteligencia de riesgo financiero.": {
    "en": "Experimental financial risk intelligence prototype.",
    "es": "Prototipo experimental de inteligencia de riesgo financiero."
  },
  "FraudLens AI inicio": {
    "en": "FraudLens AI home",
    "es": "FraudLens AI inicio"
  },
  "Navegación principal": {
    "en": "Main navigation",
    "es": "Navegación principal"
  },
  "Histograma de puntuaciones": {
    "en": "Score histogram",
    "es": "Histograma de puntuaciones"
  },
  "Filtrar predicciones": {
    "en": "Filter predictions",
    "es": "Filtrar predicciones"
  },
  "Filtrar alertas": {
    "en": "Filter alerts",
    "es": "Filtrar alertas"
  },
  "Gráficas de evaluación guardadas por el proyecto": {
    "en": "Evaluation charts saved by the project",
    "es": "Gráficas de evaluación guardadas por el proyecto"
  },
  "Cerrar": {
    "en": "Close",
    "es": "Cerrar"
  },
  "Vista previa del informe PDF": {
    "en": "PDF report preview",
    "es": "Vista previa del informe PDF"
  },
  "Cerrar inspector": {
    "en": "Close inspector",
    "es": "Cerrar inspector"
  },
  "Número de variables": {
    "en": "Number of features",
    "es": "Número de variables"
  },
  "Respuesta inválida del servidor.": {
    "en": "Invalid server response.",
    "es": "Respuesta inválida del servidor."
  },
  "No fue posible completar la solicitud.": {
    "en": "The request could not be completed.",
    "es": "No fue posible completar la solicitud."
  },
  "No hay registros para este filtro.": {
    "en": "No records match this filter.",
    "es": "No hay registros para este filtro."
  },
  "Inspeccionar ↗": {
    "en": "Inspect ↗",
    "es": "Inspeccionar ↗"
  },
  "Sospechosa": {
    "en": "Suspicious",
    "es": "Sospechosa"
  },
  "API conectada": {
    "en": "API connected",
    "es": "API conectada"
  },
  "Legítimas correctas": {
    "en": "Correctly classified legitimate",
    "es": "Legítimas correctas"
  },
  "Falsas alertas": {
    "en": "False alerts",
    "es": "Falsas alertas"
  },
  "Fraudes omitidos": {
    "en": "Missed fraud cases",
    "es": "Fraudes omitidos"
  },
  "Fraudes detectados": {
    "en": "Detected fraud cases",
    "es": "Fraudes detectados"
  },
  "Reportes no disponibles": {
    "en": "Reports unavailable",
    "es": "Reportes no disponibles"
  },
  "Selecciona un archivo CSV.": {
    "en": "Select a CSV file.",
    "es": "Selecciona un archivo CSV."
  },
  "Selecciona un CSV de hasta 24 MB.": {
    "en": "Select a CSV file up to 24 MB.",
    "es": "Selecciona un CSV de hasta 24 MB."
  },
  "Procesando transacciones con el modelo local…": {
    "en": "Processing transactions with the local model…",
    "es": "Procesando transacciones con el modelo local…"
  },
  "0 registros": {
    "en": "0 records",
    "es": "0 registros"
  },
  "Cargando operaciones…": {
    "en": "Loading transactions…",
    "es": "Cargando operaciones…"
  },
  "Predicciones históricas. Puntuaciones no calibradas.": {
    "en": "Historical predictions. Uncalibrated scores.",
    "es": "Predicciones históricas. Puntuaciones no calibradas."
  },
  "Sin detección": {
    "en": "Without detection",
    "es": "Sin detección"
  },
  "Con detección": {
    "en": "With detection",
    "es": "Con detección"
  },
  "Imagen no disponible. Ejecuta evaluacion_final.py para generarla.": {
    "en": "Image unavailable. Run evaluacion_final.py to generate it.",
    "es": "Imagen no disponible. Ejecuta evaluacion_final.py para generarla."
  },
  "Descargar archivo ↓": {
    "en": "Download file ↓",
    "es": "Descargar archivo ↓"
  },
  "Escenario hipotético en COP; no representa ahorros comprobados.": {
    "en": "Hypothetical scenario in COP; does not represent verified savings.",
    "es": "Escenario hipotético en COP; no representa ahorros comprobados."
  },
  "PDF: resumen del alcance completo y hasta 200 registros de detalle. Excel y CSV incluyen todos los registros seleccionados.": {
    "en": "PDF: summary of the full scope and up to 200 detailed records. Excel and CSV include all selected records.",
    "es": "PDF: resumen del alcance completo y hasta 200 registros de detalle. Excel y CSV incluyen todos los registros seleccionados."
  },
  "El archivo incluye todos los registros del alcance seleccionado.": {
    "en": "The file includes all records within the selected scope.",
    "es": "El archivo incluye todos los registros del alcance seleccionado."
  },
  "Resultados del último archivo analizado": {
    "en": "Results of the last analyzed file",
    "es": "Resultados del último archivo analizado"
  },
  "Registro histórico de operaciones": {
    "en": "Historical transaction register",
    "es": "Registro histórico de operaciones"
  },
  "Simulación de impacto económico": {
    "en": "Economic impact simulation",
    "es": "Simulación de impacto económico"
  },
  "Generando informe…": {
    "en": "Generating report…",
    "es": "Generando informe…"
  },
  "No se pudo generar el informe.": {
    "en": "The report could not be generated.",
    "es": "No se pudo generar el informe."
  },
  "Informe preparado. Puedes revisarlo o descargarlo.": {
    "en": "Report ready. You can review or download it.",
    "es": "Informe preparado. Puedes revisarlo o descargarlo."
  },
  "Archivo generado. Revisa las descargas del navegador.": {
    "en": "File generated. Check your browser downloads.",
    "es": "Archivo generado. Revisa las descargas del navegador."
  },
  "Sí": {
    "en": "Yes",
    "es": "Sí"
  },
  "No": {
    "en": "No",
    "es": "No"
  },
  "Calculando sensibilidad con el modelo local…": {
    "en": "Calculating sensitivity with the local model…",
    "es": "Calculando sensibilidad con el modelo local…"
  },
  "El modelo cambió. Ejecuta el escáner nuevamente.": {
    "en": "The model changed. Run the scanner again.",
    "es": "El modelo cambió. Ejecuta el escáner nuevamente."
  },
  "PUNTUACIÓN ORIGINAL": {
    "en": "ORIGINAL SCORE",
    "es": "PUNTUACIÓN ORIGINAL"
  },
  "UMBRAL": {
    "en": "THRESHOLD",
    "es": "UMBRAL"
  },
  "DECISIÓN": {
    "en": "DECISION",
    "es": "DECISIÓN"
  },
  "Procesamiento en curso · duración aún desconocida": {
    "en": "Processing in progress · duration not yet known",
    "es": "Procesamiento en curso · duración aún desconocida"
  },
  "INFERENCIA / COMPLETADA": {
    "en": "INFERENCE / COMPLETE",
    "es": "INFERENCIA / COMPLETADA"
  },
  "INFERENCIA / NO COMPLETADA": {
    "en": "INFERENCE / INCOMPLETE",
    "es": "INFERENCIA / NO COMPLETADA"
  },
  "Análisis finalizado.": {
    "en": "Analysis complete.",
    "es": "Análisis finalizado."
  },
  "No se completó el análisis.": {
    "en": "Analysis did not complete.",
    "es": "No se completó el análisis."
  },
  "Revisa el mensaje de error y vuelve a intentarlo.": {
    "en": "Check the error message and try again.",
    "es": "Revisa el mensaje de error y vuelve a intentarlo."
  },
  "PROCESADAS": {
    "en": "PROCESSED",
    "es": "PROCESADAS"
  },
  "SIN ALERTA": {
    "en": "NO ALERT",
    "es": "SIN ALERTA"
  },
  "SOSPECHOSAS": {
    "en": "SUSPICIOUS",
    "es": "SOSPECHOSAS"
  },
  "TASA DE ALERTAS": {
    "en": "ALERT RATE",
    "es": "TASA DE ALERTAS"
  },
  "El esquema del modelo no coincide con la version Kaggle.": {
    "en": "The model schema does not match the Kaggle version.",
    "es": "El esquema del modelo no coincide con la version Kaggle."
  },
  "No se pudo cargar el modelo. Verifica archivos y versiones de Python.": {
    "en": "Could not load the model. Check the files and Python versions.",
    "es": "No se pudo cargar el modelo. Verifica archivos y versiones de Python."
  },
  "Filtro desconocido.": {
    "en": "Unknown filter.",
    "es": "Filtro desconocido."
  },
  "Imagen no disponible.": {
    "en": "Image unavailable.",
    "es": "Imagen no disponible."
  },
  "El archivo supera 24 MB.": {
    "en": "File exceeds 24 MB.",
    "es": "El archivo supera 24 MB."
  },
  "No se pudo leer el CSV. Usa UTF-8 y separador coma.": {
    "en": "Could not read the CSV. Use UTF-8 and a comma delimiter.",
    "es": "No se pudo leer el CSV. Usa UTF-8 y separador coma."
  },
  "El archivo debe contener entre 1 y 50.000 transacciones.": {
    "en": "The file must contain between 1 and 50,000 transactions.",
    "es": "El archivo debe contener entre 1 y 50.000 transacciones."
  },
  "Hay valores no numericos, faltantes, infinitos o montos negativos.": {
    "en": "There are non-numeric, missing or infinite values, or negative amounts.",
    "es": "Hay valores no numericos, faltantes, infinitos o montos negativos."
  },
  "La transacción no existe en el archivo.": {
    "en": "The transaction does not exist in the file.",
    "es": "La transacción no existe en el archivo."
  },
  "El modelo no tiene una referencia de entrenamiento compatible.": {
    "en": "The model has no compatible training reference.",
    "es": "El modelo no tiene una referencia de entrenamiento compatible."
  },
  "Formato o alcance desconocido.": {
    "en": "Unknown format or scope.",
    "es": "Formato o alcance desconocido."
  },
  "Selecciona el CSV analizado.": {
    "en": "Select the analyzed CSV.",
    "es": "Selecciona el CSV analizado."
  },
  "Origen desconocido.": {
    "en": "Unknown source.",
    "es": "Origen desconocido."
  },
  "No hay registros en este alcance.": {
    "en": "No records in this scope.",
    "es": "No hay registros en este alcance."
  },
  "Regresion Logistica": {
    "en": "Logistic Regression",
    "es": "Regresion Logistica"
  },
  "Regresión Logística": {
    "en": "Logistic Regression",
    "es": "Regresión Logística"
  },
  "Los informes y archivos exportados conservan el español y los nombres originales de los campos.": {
    "en": "Reports and exported files retain Spanish and the original field names.",
    "es": "Los informes y archivos exportados conservan el español y los nombres originales de los campos."
  }
};
Object.assign(FL_TRANSLATIONS, {
  "VERIFICANDO MODO": {
    "en": "CHECKING MODE",
    "es": "VERIFICANDO MODO"
  },
  "DEMO PÚBLICA": {
    "en": "PUBLIC DEMO",
    "es": "DEMO PÚBLICA"
  },
  "Verificando el modo de la plataforma…": {
    "en": "Checking the platform mode…",
    "es": "Verificando el modo de la plataforma…"
  },
  "Reintentar conexión": {
    "en": "Retry connection",
    "es": "Reintentar conexión"
  },
  "Prueba el motor de riesgo.": {
    "en": "Try the risk engine.",
    "es": "Prueba el motor de riesgo."
  },
  "Usa exclusivamente el CSV autorizado. No necesitas cargar archivos personales.": {
    "en": "Use only the approved CSV. No personal files are needed.",
    "es": "Usa exclusivamente el CSV autorizado. No necesitas cargar archivos personales."
  },
  "Probar demostración ↗": {
    "en": "Try demo ↗",
    "es": "Probar demostración ↗"
  },
  "Descargar CSV de ejemplo ↓": {
    "en": "Download sample CSV ↓",
    "es": "Descargar CSV de ejemplo ↓"
  },
  "Hasta 500 transacciones / 512 KiB. Límites de uso compartidos. No envíes datos privados.": {
    "en": "Up to 500 transactions / 512 KiB. Shared usage limits. Do not send private data.",
    "es": "Hasta 500 transacciones / 512 KiB. Límites de uso compartidos. No envíes datos privados."
  },
  "Experimenta con el archivo autorizado y explora las señales del modelo.": {
    "en": "Experiment with the approved file and explore model signals.",
    "es": "Experimenta con el archivo autorizado y explora las señales del modelo."
  },
  "Puntuaciones no calibradas. Las alertas requieren revisión humana. Esta es una demostración experimental, no un servicio bancario.": {
    "en": "Uncalibrated scores. Alerts require human review. This is an experimental demo, not a banking service.",
    "es": "Puntuaciones no calibradas. Las alertas requieren revisión humana. Esta es una demostración experimental, no un servicio bancario."
  },
  "Puntuaciones no calibradas. Las alertas requieren revisión humana. No uses datos privados.": {
    "en": "Uncalibrated scores. Alerts require human review. Do not use private data.",
    "es": "Puntuaciones no calibradas. Las alertas requieren revisión humana. No uses datos privados."
  },
  "Modo de plataforma desconocido.": {
    "en": "Unknown platform mode.",
    "es": "Modo de plataforma desconocido."
  },
  "No se pudo verificar el modo. El escáner permanece deshabilitado.": {
    "en": "Could not verify mode. The scanner remains disabled.",
    "es": "No se pudo verificar el modo. El escáner permanece deshabilitado."
  },
  "Cargando CSV autorizado…": {
    "en": "Loading approved CSV…",
    "es": "Cargando CSV autorizado…"
  },
  "Usa el CSV autorizado de demostración.": {
    "en": "Use the approved demo CSV.",
    "es": "Usa el CSV autorizado de demostración."
  },
  "Archivo de demostración no disponible.": {
    "en": "Demo file unavailable.",
    "es": "Archivo de demostración no disponible."
  },
  "Archivo de demostración inválido.": {
    "en": "Invalid demo file.",
    "es": "Archivo de demostración inválido."
  },
  "Procesando transacciones con el modelo…": {
    "en": "Processing transactions with the model…",
    "es": "Procesando transacciones con el modelo…"
  },
  "Calculando sensibilidad con el modelo…": {
    "en": "Computing model sensitivity…",
    "es": "Calculando sensibilidad con el modelo…"
  },
  "Esperando respuesta del modelo.": {
    "en": "Waiting for the model response.",
    "es": "Esperando respuesta del modelo."
  },
  "Modo público: hasta 500 filas por informe; PDF muestra hasta 200 filas de detalle. Para grandes conjuntos históricos, selecciona Página actual.": {
    "en": "Public mode: up to 500 rows per report; PDF shows up to 200 detailed rows. For large historical sets, select Current page.",
    "es": "Modo público: hasta 500 filas por informe; PDF muestra hasta 200 filas de detalle. Para grandes conjuntos históricos, selecciona Página actual."
  },
  "Solo se admite el CSV oficial de demostración. No subas datos privados.": {
    "en": "Only the official demo CSV is accepted. Do not upload private data.",
    "es": "Solo se admite el CSV oficial de demostración. No subas datos privados."
  },
  "La demostración permite exportar hasta 500 filas. Selecciona Página actual.": {
    "en": "The demo allows up to 500 rows per export. Select Current page.",
    "es": "La demostración permite exportar hasta 500 filas. Selecciona Página actual."
  },
  "La demostración requiere HTTPS.": {
    "en": "The demo requires HTTPS.",
    "es": "La demostración requiere HTTPS."
  }
});
// Keep source strings separately so language changes preserve live UI state.
(() => {
  let language = 'es';
  try { if (localStorage.getItem('fraudlens-language') === 'en') language = 'en'; } catch {}
  const texts = new WeakMap(), attributes = new WeakMap();
  const attrNames = ['aria-label','alt','title','content'];
  function translateDynamic(value) {
    const patterns = [
      [/^Análisis completado · (.*?) · umbral (.*?)\. Las alertas no son fraudes confirmados\.$/, 'Analysis complete · $1 · threshold $2. Alerts are not confirmed fraud.'],
      [/^([\d.,]+–[\d.,]+) de ([\d.,]+)$/, '$1 of $2'],
      [/^TRX-(\d+) · Fila original del CSV(.*)$/, 'TRX-$1 · Original CSV row$2'],
      [/^([\d.,]+) transacciones procesadas por el modelo\.$/, '$1 transactions processed by the model.'],
      [/^Tiempo de solicitud: (.*?) s \(incluye transferencia y respuesta\)$/, 'Request time: $1 s (includes transfer and response)'],
      [/^Umbral fijo: (.+)$/, 'Fixed threshold: $1'],
      [/^([\d.,]+) alertas \/ ([\d.,]+) operaciones$/, '$1 alerts / $2 transactions'],
      [/^Intervalo (.*?) · ([\d.,]+) transacciones · (.*?) del archivo · ([\d.,]+) alertas\.$/, 'Interval $1 · $2 transactions · $3 of file · $4 alerts.'],
      [/^(\[.*?[)\]]): ([\d.,]+) transacciones, ([\d.,]+) alertas$/, '$1: $2 transactions, $3 alerts'],
      [/^(\[.*?[)\]]) · ([\d.,]+) operaciones$/, '$1 · $2 transactions'],
      [/^Faltan columnas: (.*)$/, 'Missing columns: $1'],
      [/^Archivo no disponible: (.*?)\. Revisa la carpeta del proyecto\.$/, 'File unavailable: $1. Check the project folder.'],
      [/^Reporte no disponible: (.*?)\.$/, 'Report unavailable: $1.'],
    ];
    const suffix=' Verifica los reportes del proyecto y recarga la página.';
    if(value.endsWith(suffix)) return localized(value.slice(0,-suffix.length),'en')+' Check the project reports and reload the page.';
    for (const [pattern,replacement] of patterns) if(pattern.test(value)) return value.replace(pattern,replacement);
    return value;
  }
  function localized(raw, lang=language) {
    const value=raw.trim();
    if (!value) return raw;
    const entry=Object.prototype.hasOwnProperty.call(FL_TRANSLATIONS,value)?FL_TRANSLATIONS[value]:null;
    const translated=entry?entry[lang]:lang==='en'?translateDynamic(value):value;
    return raw.slice(0,raw.indexOf(value))+translated+raw.slice(raw.indexOf(value)+value.length);
  }
  function applyText(node){
    const parent=node.parentElement;
    if(!parent || parent.closest('script,style,textarea,input,iframe,#lang-es,#lang-en')) return;
    // The file name is user data, never a translated label.
    if(parent.id==='file-name' && node.nodeValue.trim()!=='Hasta 50.000 filas / 24 MB' && node.nodeValue.trim()!=='Up to 50,000 rows / 24 MB')return;
    let rec=texts.get(node);
    if(!rec || node.nodeValue!==rec.rendered) rec={source:node.nodeValue,rendered:node.nodeValue};
    const output=localized(rec.source);rec.rendered=output;texts.set(node,rec);
    if(node.nodeValue!==output)node.nodeValue=output;
  }
  function applyAttributes(node){
    if(node.nodeType!==1||node.closest('script,style,iframe')&&node.tagName!=='IFRAME')return;
    let records=attributes.get(node);if(!records){records={};attributes.set(node,records);}
    for(const attr of attrNames){
      if(!node.hasAttribute(attr)||attr==='content'&&node.getAttribute('name')!=='description')continue;
      const current=node.getAttribute(attr);let rec=records[attr];
      if(!rec||current!==rec.rendered)rec={source:current,rendered:current};
      const output=localized(rec.source);rec.rendered=output;records[attr]=rec;
      if(output!==current)node.setAttribute(attr,output);
    }
  }
  function applyTree(root){
    if(root.nodeType===Node.TEXT_NODE){applyText(root);return;}
    if(root.nodeType!==Node.ELEMENT_NODE)return;
    applyAttributes(root);
    const walker=document.createTreeWalker(root,NodeFilter.SHOW_ELEMENT|NodeFilter.SHOW_TEXT);
    let node;while((node=walker.nextNode())){if(node.nodeType===Node.TEXT_NODE)applyText(node);else applyAttributes(node);}
  }
  const observer=new MutationObserver(changes=>{
    observer.disconnect();
    for(const change of changes){
      if(change.type==='characterData')applyText(change.target);
      else if(change.type==='attributes')applyAttributes(change.target);
      else for(const node of change.addedNodes)applyTree(node);
    }
    observe();
  });
  function observe(){observer.observe(document.documentElement,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:attrNames});}
  function setLanguage(lang){
    observer.disconnect();language=lang;document.documentElement.lang=lang;
    applyTree(document.documentElement);
    document.getElementById('lang-es').setAttribute('aria-pressed',String(lang==='es'));
    document.getElementById('lang-en').setAttribute('aria-pressed',String(lang==='en'));
    try {localStorage.setItem('fraudlens-language',lang);}catch{}
    observe();
  }
  document.getElementById('lang-es').addEventListener('click',()=>setLanguage('es'));
  document.getElementById('lang-en').addEventListener('click',()=>setLanguage('en'));
  setLanguage(language);
})();
