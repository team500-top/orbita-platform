import os, time
import httpx
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response

app = FastAPI(title='orbita-app-gateway', version='1.0.0')
APP_API = os.environ.get('APP_API_URL', 'http://orbita-app-api:8000')
APP_WEB = os.environ.get('APP_WEB_URL', 'http://orbita-app-web:80')
RATE = {}

@app.get('/healthz')
def healthz():
    return {'status': 'ok', 'service': 'orbita-app-gateway', 'version': '1.0.0'}

@app.get('/api/version')
def version():
    return {'version': '1.0.0', 'service': 'orbita-app-gateway'}

@app.middleware('http')
async def gateway(request: Request, call_next):
    path = request.url.path
    ip = request.client.host if request.client else 'unknown'
    now = time.time()
    bucket = int(now // 60)
    key = (ip, bucket)
    RATE[key] = RATE.get(key, 0) + 1
    if len(RATE) > 5000:
        for k in list(RATE):
            if k[1] < bucket: RATE.pop(k, None)
    if RATE[key] > 600:
        return JSONResponse({'error': 'rate_limit'}, status_code=429)
    if path.startswith('/v1/'):
        url = APP_API + path
    elif path.startswith('/api/') or path.startswith('/health'):
        url = APP_API + path
    else:
        url = APP_WEB + path
    async with httpx.AsyncClient(timeout=30.0) as client:
        body = await request.body()
        try:
            r = await client.request(request.method, url, content=body,
                                     headers={k: v for k, v in request.headers.items() if k.lower() not in ('host', 'content-length')})
        except httpx.HTTPError:
            return JSONResponse({'error': 'upstream_unavailable'}, status_code=502)
    return Response(content=r.content, status_code=r.status_code,
                    headers=dict(r.headers))
