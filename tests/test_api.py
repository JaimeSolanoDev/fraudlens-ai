"""Pruebas aisladas: nunca usan ni modifican los datos/modelos del usuario."""
import json
from io import BytesIO

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from openpyxl import load_workbook
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from backend import api
from backend import seguridad


@pytest.fixture(scope='module')
def demo(tmp_path_factory):
    root = tmp_path_factory.mktemp('fraudlens_test')
    models = root / 'models'; reports = root / 'reports'
    models.mkdir(); reports.mkdir()
    rng = np.random.default_rng(42)
    X = pd.DataFrame(rng.normal(size=(200, 29)), columns=api.VARIABLES)
    X['Amount'] = X.Amount.abs() * 100
    y = (X.V14 > 0.8).astype(int)
    model = Pipeline([('imputacion', SimpleImputer(strategy='median')), ('escalado', StandardScaler()), ('modelo', HistGradientBoostingClassifier(max_iter=8, random_state=42))])
    model.fit(X, y)
    api.joblib.dump(model, models / 'modelo_final.joblib')
    (models / 'configuracion_final.json').write_text(json.dumps({'variables':api.VARIABLES,'umbral':0.5,'modelo':'Gradient Boosting'}), encoding='utf-8')
    m = {'Modelo':'Gradient Boosting','Umbral':0.5,'Transacciones_evaluadas':4,'Accuracy':0.5,'Precision':0.5,'Recall':0.5,'F1':0.5,'ROC_AUC':0.7,'Average_Precision':0.6,'Fraudes_detectados':1,'Fraudes_no_detectados':1,'Falsas_alertas':1,'Legitimas_correctas':1}
    (reports / 'metricas_finales.json').write_text(json.dumps(m), encoding='utf-8')
    pd.DataFrame([m]).to_csv(reports / 'comparacion_optimizada.csv', index=False)
    pd.DataFrame({'Time':[0,1,2,3],'Amount':[1,2,3,4],'Class':[1,0,1,0],'Risk_Score':[.9,.8,.3,.1],'Prediction':[1,1,0,0],'Resultado':['Fraude detectado','Falsa alerta','Fraude no detectado','Legitima correcta']}).to_csv(reports / 'predicciones_finales.csv',index=False)
    raw = X.head(12).to_csv(index=False).encode()
    return models, reports, raw


@pytest.fixture
def client(demo, monkeypatch):
    models, reports, _ = demo
    monkeypatch.setattr(api, 'MODELS', models)
    monkeypatch.setattr(api, 'REPORTS', reports)
    api.load_model.cache_clear()
    with TestClient(api.app, base_url='http://127.0.0.1:8000') as c:
        yield c
    api.load_model.cache_clear()


def upload(raw, name='demo.csv'):
    return {'file': (name, raw, 'text/csv')}


def test_health_and_headers(client):
    r = client.get('/api/health')
    assert r.status_code == 200 and r.json()['version'] == '3.5'
    assert r.headers['cache-control'] == 'no-store'
    assert r.headers['x-content-type-options'] == 'nosniff'
    assert r.headers['x-frame-options'] == 'SAMEORIGIN'


def test_home_and_icon(client):
    assert client.get('/').status_code == 200
    assert client.get('/favicon.ico').status_code == 200
    assert client.get('/static/i18n.js').status_code == 200


def test_untrusted_host(client):
    assert client.get('/api/health', headers={'host':'example.org'}).status_code == 400


def test_cross_origin(client, demo):
    r = client.post('/api/predict', files=upload(demo[2]), headers={'origin':'https://example.org'})
    assert r.status_code == 403


def test_cross_site(client, demo):
    assert client.post('/api/predict', files=upload(demo[2]), headers={'sec-fetch-site':'cross-site'}).status_code == 403


def test_request_limit(client, monkeypatch):
    monkeypatch.setattr(seguridad, 'MAX_REQUEST_BYTES', 100)
    assert client.post('/api/predict', content=b'x'*101).status_code == 413


def test_stream_request_limit(client, monkeypatch):
    monkeypatch.setattr(seguridad, 'MAX_REQUEST_BYTES', 100)
    assert client.post('/api/predict', content=iter([b'x'*60,b'x'*60])).status_code == 413


def test_overview(client):
    assert client.get('/api/overview').json()['metrics']['Fraudes_detectados'] == 1


def test_alerts(client):
    assert client.get('/api/alerts?status=Falsa%20alerta').json()['total'] == 1
    assert client.get('/api/alerts?status=todas&limit=1&offset=1').json()['rows'][0]['Resultado'] == 'Falsa alerta'
    assert client.get('/api/alerts?status=incorrecto').status_code == 400
    assert client.get('/api/alerts?limit=501').status_code == 422


def test_predict(client, demo):
    r = client.post('/api/predict',files=upload(demo[2]),headers={'origin':'http://127.0.0.1:8000'})
    assert r.status_code == 200, r.text
    d = r.json(); assert d['total'] == 12 and len(d['rows']) == 12
    assert sum(x['Prediction'] for x in d['rows']) == d['alerts']
    assert all(x['Prediction'] == int(x['Risk_Score'] >= d['threshold']) for x in d['rows'])


@pytest.mark.parametrize('name,raw', [('demo.txt',b'a,b\n1,2'),('demo.csv',b'a,b\n1,2'),('demo.csv',b''),('demo.csv',b'V1,V1\n1,2'),('demo.csv',b'V1,V2\n1,2,3'),('demo.csv',b'V1,V2\n1')])
def test_invalid_files(client,name,raw):
    assert client.post('/api/predict',files=upload(raw,name)).status_code == 400


@pytest.mark.parametrize('value', ['NaN','inf','-1','texto'])
def test_invalid_amount(client,demo,value):
    X = pd.read_csv(BytesIO(demo[2])); X['Amount'] = X.Amount.astype(object); X.loc[0,'Amount'] = value
    assert client.post('/api/predict',files=upload(X.to_csv(index=False).encode())).status_code == 400


def test_csv_limit(client,demo,monkeypatch):
    monkeypatch.setattr(api,'MAX_BYTES',100)
    assert client.post('/api/predict',files=upload(demo[2])).status_code == 413


def test_row_limit(client,demo,monkeypatch):
    monkeypatch.setattr(api,'MAX_ROWS',5)
    assert client.post('/api/predict',files=upload(demo[2])).status_code == 400


def test_explain(client,demo):
    p = client.post('/api/predict',files=upload(demo[2])).json()
    r = client.post('/api/explain',files=upload(demo[2]),data={'transaction':1})
    assert r.status_code == 200, r.text
    d = r.json(); assert len(d['effects']) == 29
    assert d['score'] == pytest.approx(p['rows'][0]['Risk_Score'])
    assert all(e['delta'] == pytest.approx(d['score']-e['alternative_score']) for e in d['effects'])
    assert client.post('/api/explain',files=upload(demo[2]),data={'transaction':13}).status_code == 400


@pytest.mark.parametrize('source',['scanner','alerts','impact'])
@pytest.mark.parametrize('fmt',['pdf','xlsx','csv'])
def test_exports(client,demo,source,fmt):
    data = {'source':source,'format':fmt,'scope':'all'}
    r = client.post('/api/export',data=data,files=upload(demo[2]) if source=='scanner' else None)
    assert r.status_code == 200, r.text[:200]
    assert 'attachment' in r.headers['content-disposition']
    if fmt=='pdf': assert r.content.startswith(b'%PDF')
    elif fmt=='xlsx': assert load_workbook(BytesIO(r.content)).sheetnames == ['Resumen','Detalle']
    else: assert len(r.content.decode('utf-8-sig').splitlines()) > 1
