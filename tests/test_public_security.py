"""Ejecutar con FRAUDLENS_MODE=public-demo y origen HTTPS de prueba."""
import pytest
from fastapi.testclient import TestClient
from backend import api, seguridad
from test_api import demo, upload

pytestmark = pytest.mark.skipif(not api.PUBLIC, reason='Ejecutar aparte en modo public-demo')
ORIGIN = 'https://demo.example.com'


@pytest.fixture
def public_client(demo, monkeypatch, tmp_path):
    models, reports, raw = demo
    fixture = tmp_path / 'transacciones_demo.csv'
    fixture.write_bytes(raw)
    monkeypatch.setattr(api, 'MODELS', models)
    monkeypatch.setattr(api, 'REPORTS', reports)
    monkeypatch.setattr(api, 'DEMO_FILE', fixture)
    monkeypatch.setattr(seguridad, 'monotonic', lambda: 60.0)
    api.load_model.cache_clear()
    api.app.middleware_stack = None
    with TestClient(api.app, base_url=ORIGIN) as client:
        yield client
    api.load_model.cache_clear()
    api.app.middleware_stack = None


def test_public_health(public_client):
    r = public_client.get('/api/health')
    assert r.status_code == 200 and r.json()['mode'] == 'public-demo'
    assert 'strict-transport-security' in r.headers
    assert r.headers['cache-control'] == 'no-store'
    assert public_client.get('/docs').status_code == 404
    assert public_client.get('/openapi.json').status_code == 404


def test_public_requires_https_and_host(public_client):
    assert public_client.get('http://demo.example.com/api/health').status_code == 400
    assert public_client.get('/api/health', headers={'host': 'otro.example.com'}).status_code == 400


def test_public_sample(public_client, demo):
    r = public_client.get('/api/demo-file')
    assert r.status_code == 200 and r.content == demo[2]
    r = public_client.post('/api/predict', files=upload(r.content), headers={'origin': ORIGIN})
    assert r.status_code == 200, r.text
    assert r.json()['total'] == 12


def test_public_reject_other_csv(public_client, demo):
    for path, data in [('/api/predict', {}), ('/api/explain', {'transaction': 1}),
                       ('/api/export', {'source': 'scanner', 'format': 'csv'})]:
        assert public_client.post(path, data=data, files=upload(demo[2]+b'\n')).status_code == 403


def test_public_cross_origin(public_client, demo):
    assert public_client.post('/api/predict', files=upload(demo[2]), headers={'origin':'https://otro.example.com'}).status_code == 403


def test_public_request_size(public_client):
    limit = seguridad.PUBLIC_REQUEST_BYTES
    assert public_client.post('/api/predict', content=b'x'*(limit+1)).status_code == 413
    assert public_client.post('/api/predict', content=iter([b'x'*limit,b'x'])).status_code == 413


def test_public_write_rate_limit(public_client):
    for i in range(10):
        r = public_client.post('/api/predict', files=upload(b'no autorizado'), headers={'X-Forwarded-For': f'192.0.2.{i}'})
        assert r.status_code == 403
    r = public_client.post('/api/predict', files=upload(b'no autorizado'))
    assert r.status_code == 429 and r.headers['retry-after'] == '60'


def test_public_read_rate_limit(public_client):
    for _ in range(60):
        assert public_client.get('/api/health').status_code == 200
    assert public_client.get('/api/health').status_code == 429


def test_public_export_cap(public_client, monkeypatch):
    monkeypatch.setattr(api, 'PUBLIC_EXPORT_ROWS', 2)
    r = public_client.post('/api/export', data={'source':'alerts','format':'pdf','scope':'all'})
    assert r.status_code == 413
    monkeypatch.setattr(api, 'PUBLIC_EXPORT_ROWS', 500)
    r = public_client.post('/api/export', data={'source':'alerts','format':'pdf','scope':'all'})
    assert r.status_code == 200 and r.content.startswith(b'%PDF')


def test_public_explain_and_scanner_export(public_client, demo):
    r = public_client.post('/api/explain', data={'transaction':1}, files=upload(demo[2]))
    assert r.status_code == 200 and len(r.json()['effects']) == 29
    r = public_client.post('/api/export', data={'source':'scanner','format':'xlsx'}, files=upload(demo[2]))
    assert r.status_code == 200 and r.content.startswith(b'PK')


def test_public_alerts_fields(public_client):
    r = public_client.get('/api/alerts?status=todas')
    assert r.status_code == 200
    assert set(r.json()['rows'][0]) == {'Transaccion','Amount','Risk_Score','Prediction','Resultado'}


def test_public_missing_sample(public_client, monkeypatch, tmp_path):
    monkeypatch.setattr(api, 'DEMO_FILE', tmp_path/'missing.csv')
    assert public_client.get('/api/demo-file').status_code == 503


def test_public_concurrency():
    import asyncio

    async def run():
        release = asyncio.Event()
        entered = asyncio.Event()
        running = 0
        async def downstream(scope, receive, send):
            nonlocal running
            running += 1
            if running == 2:
                entered.set()
            await release.wait()
            await send({'type': 'http.response.start', 'status': 200, 'headers': []})
            await send({'type': 'http.response.body', 'body': b'ok'})
        middleware = seguridad.LocalSecurityMiddleware(downstream, public=True, public_origin=ORIGIN)
        async def request():
            messages = []
            async def receive():
                return {'type': 'http.request', 'body': b'', 'more_body': False}
            async def send(event):
                messages.append(event)
            scope = {'type': 'http', 'scheme': 'https', 'method': 'POST', 'path': '/api/predict',
                     'headers': [(b'host', b'demo.example.com')], 'client': ('192.0.2.1', 0)}
            await middleware(scope, receive, send)
            return messages[0]['status']
        tasks = [asyncio.create_task(request()) for _ in range(2)]
        try:
            await asyncio.wait_for(entered.wait(), timeout=2)
            assert await asyncio.wait_for(request(), timeout=2) == 503
        finally:
            release.set()
            assert await asyncio.gather(*tasks) == [200, 200]
        assert await request() == 200
    asyncio.run(run())
