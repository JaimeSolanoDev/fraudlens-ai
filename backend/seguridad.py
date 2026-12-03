"""Protecciones para el prototipo local. No sustituye autenticación ni TLS."""
from starlette.datastructures import Headers, MutableHeaders
from starlette.responses import JSONResponse

MAX_REQUEST_BYTES = 25 * 1024 * 1024  # 24 MiB de CSV + envoltura multipart


class LocalSecurityMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            return await self.app(scope, receive, send)
        headers = Headers(scope=scope)
        method = scope['method']
        path = scope['path']

        async def secure_send(message):
            if message['type'] == 'http.response.start':
                out = MutableHeaders(scope=message)
                out['X-Content-Type-Options'] = 'nosniff'
                out['Referrer-Policy'] = 'no-referrer'
                out['X-Frame-Options'] = 'SAMEORIGIN'
                if path.startswith('/api/'):
                    out['Cache-Control'] = 'no-store'
            await send(message)

        async def reject(status, detail):
            await JSONResponse({'detail': detail}, status_code=status)(scope, receive, secure_send)

        if method not in {'GET', 'HEAD', 'OPTIONS'}:
            origin = headers.get('origin')
            expected = f"{scope['scheme']}://{headers.get('host', '')}"
            if (origin is not None and origin != expected) or headers.get('sec-fetch-site') == 'cross-site':
                return await reject(403, 'Solicitud de otro origen no permitida.')
            if path.startswith('/api/'):
                declared = headers.get('content-length')
                if declared is not None:
                    try:
                        size = int(declared)
                        if size < 0:
                            raise ValueError
                    except ValueError:
                        return await reject(400, 'Longitud de solicitud inválida.')
                    if size > MAX_REQUEST_BYTES:
                        return await reject(413, 'La solicitud supera 25 MB.')
                # Limitar también solicitudes sin Content-Length, antes del parser multipart.
                buffer = bytearray()
                while True:
                    event = await receive()
                    if event['type'] == 'http.disconnect':
                        return
                    chunk = event.get('body', b'')
                    if len(buffer) + len(chunk) > MAX_REQUEST_BYTES:
                        return await reject(413, 'La solicitud supera 25 MB.')
                    buffer.extend(chunk)
                    if not event.get('more_body', False):
                        break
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
