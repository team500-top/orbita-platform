import time
from fastapi import FastAPI
from pydantic import BaseModel
from common import db
from registry import SERVICES, OKR

app = FastAPI(title='orbita-office-api', version='1.0.0')

@app.get('/healthz')
def healthz(): return {'status':'ok','service':'orbita-office-api','version':'1.0.0'}
@app.get('/api/version')
def version(): return {'version':'1.0.0','service':'orbita-office-api'}
@app.get('/v1/services')
def services():
    return [{'id':s[0],'name':s[1],'objective':s[2],'io':s[3],'us2':s[4],'model':s[5],'kpi':s[6]} for s in SERVICES]
@app.get('/v1/okr')
def okr():
    return [{'objective':o[0],'kr':o[1],'name':o[2],'target':o[3],'alert':o[4],'service':o[5]} for o in OKR]
@app.get('/v1/dashboard')
def dashboard():
    pubs = db.one('SELECT count(*) AS n FROM publications') or {'n':0}
    done = db.one("SELECT count(*) AS n FROM publications WHERE status='published'") or {'n':0}
    runs = db.one('SELECT count(*) AS n FROM service_runs') or {'n':0}
    fin = db.query('SELECT * FROM finance_snapshots ORDER BY period DESC LIMIT 7', fetch=True)
    return {'services':len(SERVICES),'okr':len(OKR),'publications_total':pubs['n'],
            'publications_published':done['n'],'service_runs':runs['n'],
            'budget_rub_month':50000,'valentin_hours_day_limit':4,'finance':fin}
@app.get('/v1/content')
def content(limit: int = 50):
    return db.query('SELECT publish_date,publish_time,resource,format,topic,service,model,kpi,status '
                    'FROM publications ORDER BY publish_date,publish_time LIMIT %s', (limit,), fetch=True)
@app.get('/v1/calendar')
def calendar():
    return {'start':'2027-01-10','first_workday':'2027-01-11','end':'2027-07-09',
            'workdays':130,'hours_per_day_max':4,'saturday':'нерабочий','sunday':'нерабочий'}
@app.get('/v1/marketing')
def marketing(limit: int = 50):
    return db.query('SELECT publish_date,resource,format,topic FROM publications ORDER BY publish_date LIMIT %s', (limit,), fetch=True)
class RunIn(BaseModel):
    service_id: str
@app.post('/v1/run')
def run_service(inp: RunIn):
    t0 = time.time()
    known = any(s[0] == inp.service_id for s in SERVICES)
    db.query('INSERT INTO service_runs(service_id,status,duration_ms,detail) VALUES(%s,%s,%s,%s)',
             (inp.service_id, 'ok' if known else 'unknown_service', int((time.time()-t0)*1000), 'US2'))
    return {'ok': known, 'service_id': inp.service_id}
