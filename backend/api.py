"""FraudLens AI | API local y demostración pública para el prototipo de portafolio."""
from pathlib import Path
from functools import lru_cache
from io import BytesIO
import json
import csv
import logging

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, File, UploadFile, HTTPException, Query, Form
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
from backend.seguridad import (
    LocalSecurityMiddleware, PUBLIC, ALLOWED_HOSTS,
    PUBLIC_CSV_BYTES, PUBLIC_MAX_ROWS, PUBLIC_EXPORT_ROWS,
)

BASE = Path(__file__).resolve().parent.parent
MODELS = BASE / 'models'
REPORTS = BASE / 'reports'
FRONTEND = BASE / 'frontend'
VARIABLES = [f'V{i}' for i in range(1, 29)] + ['Amount']
MAX_ROWS = PUBLIC_MAX_ROWS if PUBLIC else 50000
MAX_BYTES = PUBLIC_CSV_BYTES if PUBLIC else 24 * 1024 * 1024
DEMO_FILE = BASE / 'demo' / 'transacciones_demo.csv'
app = FastAPI(title='FraudLens AI', version='3.5',
              docs_url=None if PUBLIC else '/docs',
              redoc_url=None if PUBLIC else '/redoc',
              openapi_url=None if PUBLIC else '/openapi.json')
app.add_middleware(TrustedHostMiddleware, allowed_hosts=ALLOWED_HOSTS, www_redirect=False)
app.add_middleware(LocalSecurityMiddleware)
app.mount('/static', StaticFiles(directory=FRONTEND), name='static')


def read_json(path):
    try:
        return json.loads(path.read_text(encoding='utf-8-sig'))
    except (OSError, ValueError) as exc:
        raise HTTPException(503, f'Archivo no disponible: {path.name}. Revisa la carpeta del proyecto.') from exc


def read_table(path):
    try:
        return pd.read_csv(path)
    except (OSError, ValueError) as exc:
        raise HTTPException(503, f'Reporte no disponible: {path.name}.') from exc


def records(frame):
    # JSON compatible: convierte NaN a null y conserva precision numerica.
    return json.loads(frame.to_json(orient='records', double_precision=15))


@lru_cache(maxsize=1)
def load_model():
    config = read_json(MODELS / 'configuracion_final.json')
    if config.get('variables') != VARIABLES:
        raise HTTPException(503, 'El esquema del modelo no coincide con la version Kaggle.')
    try:
        # Cargar exclusivamente el modelo local que entrenaste; nunca un archivo subido.
        model = joblib.load(MODELS / 'modelo_final.joblib')
        threshold = float(config['umbral'])
        if not 0 <= threshold <= 1 or list(model.classes_) != [0, 1]:
            raise ValueError('Configuracion incompatible')
    except Exception as exc:
        logging.exception('No se pudo cargar el modelo local')
        raise HTTPException(503, 'No se pudo cargar el modelo. Verifica archivos y versiones de Python.') from exc
    return model, config, threshold


@app.get('/')
def home():
    return FileResponse(FRONTEND / 'index.html')


@app.get('/favicon.ico', include_in_schema=False)
def favicon():
    return FileResponse(FRONTEND / 'favicon.svg', media_type='image/svg+xml')


@app.get('/api/health')
def health():
    return {'status': 'ok', 'version': '3.5', 'mode': 'public-demo' if PUBLIC else 'local-demo'}


def approved_demo_bytes():
    # Único archivo permitido en la demostración; no se toma de una ruta del visitante.
    try:
        with DEMO_FILE.open('rb') as f:
            raw = f.read(PUBLIC_CSV_BYTES + 1)
    except OSError as exc:
        raise HTTPException(503, 'Archivo de demostración no disponible.') from exc
    if not raw or len(raw) > PUBLIC_CSV_BYTES:
        raise HTTPException(503, 'Archivo de demostración inválido.')
    return raw


@app.get('/api/demo-file')
def demo_file():
    if not PUBLIC:
        raise HTTPException(404, 'Disponible únicamente en modo público.')
    return Response(approved_demo_bytes(), media_type='text/csv',
                    headers={'Content-Disposition': 'attachment; filename="transacciones_demo.csv"'})


@app.get('/api/overview')
def overview():
    metrics = read_json(REPORTS / 'metricas_finales.json')
    return {'metrics': metrics, 'model_comparison': records(read_table(REPORTS / 'comparacion_optimizada.csv'))}


@app.get('/api/alerts')
def alerts(status: str = 'alertas', limit: int = Query(50, ge=1, le=500), offset: int = Query(0, ge=0)):
    df = filtered_alerts(status)
    return {'total': len(df), 'rows': records(df.iloc[offset:offset + limit])}


def filtered_alerts(status):
    df = read_table(REPORTS / 'predicciones_finales.csv')
    df.insert(0, 'Transaccion', np.arange(1, len(df) + 1))
    allowed = {'alertas', 'todas', 'Fraude detectado', 'Falsa alerta', 'Fraude no detectado', 'Legitima correcta'}
    if status not in allowed:
        raise HTTPException(400, 'Filtro desconocido.')
    if status == 'alertas':
        df = df[df['Prediction'] == 1]
    elif status != 'todas':
        df = df[df['Resultado'] == status]
    if PUBLIC:
        df = df[['Transaccion', 'Amount', 'Risk_Score', 'Prediction', 'Resultado']]
    return df.sort_values('Risk_Score', ascending=False, kind='stable')


@app.get('/api/evaluation-image')
def evaluation_image():
    path = REPORTS / 'evaluacion_final.png'
    if not path.is_file():
        raise HTTPException(404, 'Imagen no disponible.')
    return FileResponse(path, media_type='image/png')


@app.post('/api/predict')
def predict(file: UploadFile = File(...)):
    return predict_file(file)


def read_input(file):
    try:
        if not (file.filename or '').lower().endswith('.csv'):
            raise HTTPException(400, 'Selecciona un archivo CSV.')
        raw = file.file.read(MAX_BYTES + 1)
    finally:
        file.file.close()
    if len(raw) > MAX_BYTES:
        raise HTTPException(413, 'El archivo supera el límite permitido.')
    if PUBLIC and raw != approved_demo_bytes():
        raise HTTPException(403, 'Solo se admite el CSV oficial de demostración. No subas datos privados.')
    try:
        from io import TextIOWrapper
        with TextIOWrapper(BytesIO(raw), encoding='utf-8-sig', newline='') as text:
            reader = csv.reader(text, strict=True)
            header = next(reader, [])
            if len(header) != len(set(header)):
                raise HTTPException(400, 'El CSV contiene columnas duplicadas.')
            # Rechazar filas con campos de más o de menos (no inferir un índice).
            for number, row in enumerate(reader, 1):
                if number > MAX_ROWS:
                    raise HTTPException(400, f'El archivo debe contener entre 1 y {MAX_ROWS:,} transacciones.')
                if len(row) != len(header):
                    raise HTTPException(400, 'El CSV contiene filas con un número incorrecto de columnas.')
        df = pd.read_csv(BytesIO(raw), nrows=MAX_ROWS + 1, encoding='utf-8-sig')
    except (ValueError, UnicodeError, pd.errors.ParserError, csv.Error) as exc:
        raise HTTPException(400, 'No se pudo leer el CSV. Usa UTF-8 y separador coma.') from exc
    if df.empty or len(df) > MAX_ROWS:
        raise HTTPException(400, f'El archivo debe contener entre 1 y {MAX_ROWS:,} transacciones.')
    missing = [column for column in VARIABLES if column not in df.columns]
    if missing:
        raise HTTPException(400, 'Faltan columnas: ' + ', '.join(missing))
    X = df[VARIABLES].apply(pd.to_numeric, errors='coerce')
    if not np.isfinite(X.to_numpy(dtype=float)).all() or (X['Amount'] < 0).any():
        raise HTTPException(400, 'Hay valores no numericos, faltantes, infinitos o montos negativos.')
    return X


def predict_file(file):
    X = read_input(file)
    model, config, threshold = load_model()
    scores = model.predict_proba(X)[:, 1]
    if not np.isfinite(scores).all() or ((scores < 0) | (scores > 1)).any():
        raise HTTPException(503, 'El modelo devolvió puntuaciones inválidas.')
    predictions = (scores >= threshold).astype(int)
    rows = pd.DataFrame({'Transaccion': np.arange(1, len(X) + 1), 'Amount': X['Amount'].to_numpy(), 'Risk_Score': scores, 'Prediction': predictions})
    rows['Estado'] = np.where(predictions == 1, 'Sospechosa', 'Sin alerta')
    # Conservar el orden y los scores completos para evitar redondear el umbral.
    return {'total': len(rows), 'alerts': int(predictions.sum()), 'threshold': threshold,
            'model': config['modelo'], 'rows': rows.to_dict(orient='records')}


@app.post('/api/explain')
def explain(file: UploadFile = File(...), transaction: int = Form(..., ge=1, le=MAX_ROWS)):
    from backend.explicabilidad import explain_transaction
    X = read_input(file)
    if transaction > len(X):
        raise HTTPException(400, 'La transacción no existe en el archivo.')
    model, config, threshold = load_model()
    try:
        result = explain_transaction(model, VARIABLES, X.iloc[transaction - 1], threshold)
    except (ValueError, KeyError, AttributeError) as exc:
        logging.exception('No fue posible explicar la transacción')
        raise HTTPException(503, 'El modelo no tiene una referencia de entrenamiento compatible.') from exc
    return {**result, 'transaction': transaction, 'model': config['modelo']}


@app.post('/api/export')
def export_report(source: str = Form(...), format: str = Form(...), scope: str = Form('filtered'), status: str = Form('all'), offset: int = Form(0, ge=0), loss: float = Form(250000, ge=0, le=1e11), review: float = Form(10000, ge=0, le=1e11), implementation: float = Form(0, ge=0, le=1e11), effectiveness: float = Form(80, ge=0, le=100), file: UploadFile | None = File(None)):
    from backend.exportaciones import csv_bytes, excel_bytes, pdf_bytes
    if PUBLIC and source != 'scanner' and file is not None:
        file.file.close()
        raise HTTPException(400, 'No se admite un archivo en este tipo de informe.')
    if format not in {'pdf', 'xlsx', 'csv'} or scope not in {'page', 'filtered', 'all'}:
        raise HTTPException(400, 'Formato o alcance desconocido.')
    headers = ['Transacción', 'Monto original', 'Puntuación', 'Estado']
    chart = None
    if source == 'scanner':
        if file is None:
            raise HTTPException(400, 'Selecciona el CSV analizado.')
        result = predict_file(file)
        model = result['model']
        frame = pd.DataFrame(result['rows']).sort_values('Risk_Score', ascending=False, kind='stable')
        if status not in {'all','0','1'}:
            raise HTTPException(400, 'Filtro desconocido.')
        if scope != 'all' and status != 'all':
            frame = frame[frame.Prediction == int(status)]
        if scope == 'page':
            frame = frame.iloc[offset:offset+50]
        title = 'Informe de análisis de riesgo'
        state = 'Estado'
        notes = 'Resultados de inferencia local sobre el archivo seleccionado. Las alertas no son fraudes confirmados y requieren revisión humana. Las puntuaciones no son probabilidades calibradas. Umbral: '+format_score(result['threshold'])+'. Montos en la unidad original del archivo.'
    elif source == 'alerts':
        model = read_json(REPORTS / 'metricas_finales.json')['Modelo']
        frame = filtered_alerts('todas' if scope == 'all' else status)
        if scope == 'page':
            frame = frame.iloc[offset:offset+50]
        title = 'Informe de alertas históricas'
        state = 'Resultado'
        notes = 'Predicciones y etiquetas de referencia del conjunto reservado de Kaggle. No es monitoreo en vivo ni validación bancaria. Las puntuaciones no están calibradas. Montos en la unidad original del dataset.'
    elif source == 'impact':
        m = read_json(REPORTS / 'metricas_finales.json')
        model = m['Modelo']
        tp, fn, fp = [m[k] for k in ('Fraudes_detectados','Fraudes_no_detectados','Falsas_alertas')]
        before = round((tp+fn)*loss, 2)
        after = round((fn+tp*(1-effectiveness/100))*loss+(tp+fp)*review+implementation, 2)
        benefit = round(before-after, 2)
        title='Informe de impacto económico'
        scope_text='Escenario hipotético / COP'
        summary=[('Costo sin detección (COP)',before),('Costo con detección (COP)',after),('Beneficio hipotético (COP)',benefit)]
        headers=['Concepto','Valor']
        rows=[('Pérdida estimada por fraude (COP)',loss),('Costo de revisión (COP)',review),('Costo adicional (COP)',implementation),('Prevención estimada (%)',effectiveness),('Fraudes detectados históricamente',tp),('Fraudes omitidos históricamente',fn),('Falsas alertas históricas',fp)]+summary
        notes='Simulación basada en métricas históricas y supuestos ingresados. No representa pérdidas ni ahorros bancarios comprobados. No incluye costos adicionales no declarados.'
        chart=[('Sin detección',before),('Con detección',after)]
    else:
        raise HTTPException(400, 'Origen desconocido.')
    if source != 'impact':
        if frame.empty:
            raise HTTPException(400, 'No hay registros en este alcance.')
        scope_text={'page':'Página actual','filtered':'Todos los resultados filtrados','all':'Análisis completo'}[scope]
        if scope != 'all': scope_text += ' / filtro: '+({'all':'Todas','0':'Sin alerta','1':'Sospechosas','alertas':'Todas las alertas','todas':'Todas las transacciones'}.get(status,status))
        alerts_count=int(frame.Prediction.sum())
        summary=[('Transacciones en el alcance',len(frame)),('Alertas generadas',alerts_count),('Sin alerta',len(frame)-alerts_count),('Tasa de alertas',f'{alerts_count/len(frame):.2%}')]
        if source == 'alerts':
            summary += [(label,int((frame.Resultado==label).sum())) for label in ('Fraude detectado','Falsa alerta','Fraude no detectado')]
        rows=[('TRX-'+str(int(i)).zfill(5),float(a),float(r),str(t)) for i,a,r,t in frame[['Transaccion','Amount','Risk_Score',state]].itertuples(index=False,name=None)]
        chart=[('Sin alerta',len(frame)-alerts_count),('Alertas',alerts_count)]
    if PUBLIC and len(rows) > PUBLIC_EXPORT_ROWS:
        raise HTTPException(413, 'La demostración permite exportar hasta 500 filas. Selecciona Página actual.')
    if format == 'pdf':
        payload=pdf_bytes(title,scope_text,model,notes,summary,headers,rows,chart)
        media='application/pdf'
    elif format == 'xlsx':
        payload=excel_bytes(title,scope_text,model,notes,summary,headers,rows)
        media='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    else:
        payload=csv_bytes(headers,rows)
        media='text/csv; charset=utf-8'
    return Response(payload,media_type=media,headers={'Content-Disposition':f'attachment; filename="fraudlens_{source}.{format}"','Cache-Control':'no-store'})


def format_score(x):
    return f'{x:.17g}'
