import os
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response

app = FastAPI(title='orbita-office-gateway', version='1.0.0')
OFFICE_API = os.environ.get('OFFICE_API_URL', 'http://orbita-office-api:8001')
TOKEN = os.environ.get('INTERNAL_TOKEN', '')

@app.get('/healthz')
def healthz():
    return {'status': 'ok', 'service': 'orbita-office-gateway', 'version': '1.0.0'}
@app.get('/api/version')
def version():
    return {'version': '1.0.0', 'service': 'orbita-office-gateway'}

@app.middleware('http')
async def guard(request: Request, call_next):
    path = request.url.path
    if path.startswith('/v1/') or path.startswith('/api/'):
        if TOKEN:
            supplied = request.headers.get('X-Internal-Token', '')
            authelia = request.headers.get('Remote-User', '')
            if supplied != TOKEN and not authelia:
                return JSONResponse({'error': 'unauthorized'}, status_code=401)
        async with httpx.AsyncClient(timeout=60.0) as client:
            body = await request.body()
            try:
                r = await client.request(request.method, OFFICE_API + path, content=body,
                                         headers={k: v for k, v in request.headers.items() if k.lower() not in ('host', 'content-length')})
            except httpx.HTTPError:
                return JSONResponse({'error': 'upstream_unavailable'}, status_code=502)
        return Response(content=r.content, status_code=r.status_code, headers=dict(r.headers))
    return await call_next(request)
