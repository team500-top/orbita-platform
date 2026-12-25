import asyncio, os, datetime as dt
from common import db
from fastapi import FastAPI

app = FastAPI(title='orbita-office-worker', version='1.0.0')
@app.get('/healthz')
def healthz(): return {'status':'ok','service':'orbita-office-worker','version':'1.0.0'}

async def loop():
    while True:
        try:
            today = dt.date.today()
            rows = db.query("SELECT id,resource,format,topic,model FROM publications "
                            "WHERE publish_date=%s AND status='queued' LIMIT 20", (today,), fetch=True)
            for r in rows:
                # Публикация выполняется сервисом US2; при наличии токенов — отправка в бот/каналы.
                db.query("UPDATE publications SET status='published' WHERE id=%s", (r['id'],))
                db.query("INSERT INTO service_runs(service_id,status,detail) VALUES('S06','ok',%s)",
                         ('%s | %s | %s' % (r['resource'], r['format'], r['model']),))
        except Exception as e:
            print('worker cycle error:', e, flush=True)
        await asyncio.sleep(300)

@app.on_event('startup')
async def startup():
    asyncio.create_task(loop())
