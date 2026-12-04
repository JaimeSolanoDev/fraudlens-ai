"""Protecciones locales y de demostración. TLS y límites de red: proxy externo."""
import asyncio
import os
import re
from time import monotonic
from urllib.parse import urlsplit

from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import JSONResponse

MAX_REQUEST_BYTES = 25 * 1024 * 1024
PUBLIC_REQUEST_BYTES = 1024 * 1024
PUBLIC_CSV_BYTES = 512 * 1024
PUBLIC_MAX_ROWS = 500
PUBLIC_EXPORT_ROWS = 500

MODE = os.getenv('FRAUDLENS_MODE', 'local').strip().lower()
if MODE not in {'local', 'public-demo'}:
    raise RuntimeError('FRAUDLENS_MODE debe ser local o public-demo.')
PUBLIC = MODE == 'public-demo'
PUBLIC_ORIGIN = ''
ALLOWED_HOSTS = ['127.0.0.1', 'localhost']
if PUBLIC:
    origin = os.getenv('FRAUDLENS_PUBLIC_ORIGIN', '').strip()
    parsed = urlsplit(origin)
    # Exigir un dominio HTTPS exacto, sin comodines, rutas ni credenciales.
    host = parsed.hostname or ''
    if (parsed.scheme != 'https' or origin != f'https://{host}' or
            '.' not in host or not re.fullmatch(r'[a-z0-9.-]+', host) or
            any(not re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', label)
                for label in host.split('.'))):
        raise RuntimeError('Configura FRAUDLENS_PUBLIC_ORIGIN como https://tu-dominio.com (sin barra final).')
    PUBLIC_ORIGIN = origin
    ALLOWED_HOSTS = [host]


class LocalSecurityMiddleware:
    def __init__(self, app, public=PUBLIC, public_origin=PUBLIC_ORIGIN):
        self.app = app
        self.public = public
        self.public_origin = public_origin
        self.window = -1
        self.global_counts = [0, 0]
        self.clients = {}
        self.active = 0
        self.active_writes = 0

    def allow(self, client, write):
        # Una sola instancia/worker; no confiar directamente en X-Forwarded-For.
        window = int(monotonic() // 60)
        if window != self.window:
            self.window = window
            self.global_counts = [0, 0]
            self.clients.clear()
        kind = int(write)
        global_limit = (120, 20)[kind]
        client_limit = (60, 10)[kind]
        if self.global_counts[kind] >= global_limit:
            return False
        counts = self.clients.setdefault(client, [0, 0])
        if counts[kind] >= client_limit:
            return False
        counts[kind] += 1
        self.global_counts[kind] += 1
        return True

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            return await self.app(scope, receive, send)
        headers = Headers(scope=scope)
        method = scope['method']
        path = scope['path']
        is_api = path.startswith('/api/')
        write = method not in {'GET', 'HEAD', 'OPTIONS'}

        async def secure_send(message):
            if message['type'] == 'http.response.start':
                out = MutableHeaders(scope=message)
                out['X-Content-Type-Options'] = 'nosniff'
                out['Referrer-Policy'] = 'no-referrer'
                out['X-Frame-Options'] = 'SAMEORIGIN'
                if self.public:
                    out['Permissions-Policy'] = 'camera=(), microphone=(), geolocation=()'
                    if scope['scheme'] == 'https':
                        out['Strict-Transport-Security'] = 'max-age=86400'
                if is_api:
                    out['Cache-Control'] = 'no-store'
            await send(message)

        async def reject(status, detail, extra=None):
            await JSONResponse({'detail': detail}, status_code=status,
                               headers=extra)(scope, receive, secure_send)

        if self.public and scope['scheme'] != 'https':
            return await reject(400, 'La demostración requiere HTTPS.')
        if write:
            origin = headers.get('origin')
            expected = self.public_origin if self.public else f"{scope['scheme']}://{headers.get('host', '')}"
            if (origin is not None and origin != expected) or headers.get('sec-fetch-site') == 'cross-site':
                return await reject(403, 'Solicitud de otro origen no permitida.')

        counted = self.public and is_api
        if counted:
            client = (scope.get('client') or ('unknown', 0))[0]
            if not self.allow(client, write):
                return await reject(429, 'Límite de solicitudes de demostración alcanzado.', {'Retry-After': '60'})
            if self.active >= 4 or (write and self.active_writes >= 2):
                return await reject(503, 'Demostración ocupada. Intenta nuevamente.', {'Retry-After': '5'})
            self.active += 1
            self.active_writes += int(write)
        try:
            if write and is_api:
                limit = PUBLIC_REQUEST_BYTES if self.public else MAX_REQUEST_BYTES
                declared = headers.get('content-length')
                if declared is not None:
                    try:
                        size = int(declared)
                        if size < 0:
                            raise ValueError
                    except ValueError:
                        return await reject(400, 'Longitud de solicitud inválida.')
                    if size > limit:
                        return await reject(413, 'La solicitud supera el límite de tamaño.')
                buffer = bytearray()

                async def read_body():
                    while True:
                        event = await receive()
                        if event['type'] == 'http.disconnect':
                            return False
                        chunk = event.get('body', b'')
                        if len(buffer) + len(chunk) > limit:
                            return None
                        buffer.extend(chunk)
                        if not event.get('more_body', False):
                            return True

                try:
                    if self.public:
                        async with asyncio.timeout(10):
                            complete = await read_body()
                    else:
                        complete = await read_body()
                except TimeoutError:
                    return await reject(408, 'Tiempo de carga excedido.')
                if complete is False:
                    return
                if complete is None:
                    return await reject(413, 'La solicitud supera el límite de tamaño.')
                body = bytes(buffer)
                del buffer
                delivered = False

                async def replay():
                    nonlocal delivered
                    if not delivered:
                        delivered = True
                        return {'type': 'http.request', 'body': body, 'more_body': False}
                    return await receive()

                return await self.app(scope, replay, secure_send)
            return await self.app(scope, receive, secure_send)
        finally:
            if counted:
                self.active -= 1
                self.active_writes -= int(write)
