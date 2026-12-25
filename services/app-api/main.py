from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from common import db

app = FastAPI(title='orbita-app-api', version='1.0.0')

class RegisterIn(BaseModel):
    name: str
    telegram_id: int | None = None
    stage: str = 'idea'
    niche: str = ''
    channel: str = 'organic'

class ProjectIn(BaseModel):
    user_id: int
    name: str
    slug: str
    stage: str = 'idea'
    revenue_month_usd: float = 0
    public_metrics: dict = {}
    private_metrics: dict = {}
    pitch_deck_url: str = ''

@app.get('/healthz')
def healthz():
    return {'status': 'ok', 'service': 'orbita-app-api', 'version': '1.0.0'}
@app.get('/api/version')
def version():
    return {'version': '1.0.0', 'service': 'orbita-app-api'}

@app.get('/v1/open')
def open_info():
    return {'service': 'OPEN / Большой эфир', 'schedule': 'Среда 19:00–20:30 МСК',
            'price': 0, 'format': '90 минут, разборы, «Маршрут»'}

@app.post('/v1/open/register')
def register(inp: RegisterIn):
    db.query('INSERT INTO users(telegram_id,name,stage,niche,channel) VALUES(%s,%s,%s,%s,%s)',
             (inp.telegram_id, inp.name, inp.stage, inp.niche, inp.channel))
    db.query('INSERT INTO events(kind,payload) VALUES(%s,%s::jsonb)', ('open_register', db.json.dumps(inp.model_dump())))
    return {'ok': True, 'stage': 'open'}

@app.get('/v1/club')
def club_info():
    return {'service': 'Орбита Клаб', 'price_usd_month': 50,
            'contains': ['малая группа 8–10', '«Сейф знаний»', 'менторская гостиная', '«Барометр»', '«Маршрут»']}

@app.post('/v1/club/{user_id}/onboarding')
def club_onboard(user_id: int, step: int = 1):
    db.query('INSERT INTO club_members(user_id,onboarding_step) VALUES(%s,%s) '
             'ON CONFLICT(user_id) DO UPDATE SET onboarding_step=EXCLUDED.onboarding_step', (user_id, step))
    return {'ok': True, 'onboarding_step': step}

@app.get('/v1/tracking')
def tracking_info():
    return {'tariffs': {'3 бесплатные сессии': 0, 'Traction': 400, 'Unicorn': 1500, 'Individual': 3000},
            'condition': '3 бесплатные сессии только под публикацию кейса'}

@app.post('/v1/tracking/lead')
def tracking_lead(user_id: int, consent: bool = False):
    if not consent:
        raise HTTPException(400, 'Требуется согласие на публикацию кейса')
    db.query('INSERT INTO tracking_leads(user_id,publication_consent) VALUES(%s,true)', (user_id,))
    return {'ok': True, 'status': 'diagnostic'}

@app.get('/v1/pulse')
def pulse():
    return db.query('SELECT id,name,slug,stage,revenue_month_usd,public_metrics FROM projects ORDER BY id DESC LIMIT 100', fetch=True)

@app.post('/v1/pulse/project')
def add_project(inp: ProjectIn):
    db.query('INSERT INTO projects(owner_id,name,slug,stage,revenue_month_usd,public_metrics,private_metrics,pitch_deck_url) '
             'VALUES(%s,%s,%s,%s,%s,%s::jsonb,%s::jsonb,%s)',
             (inp.user_id, inp.name, inp.slug, inp.stage, inp.revenue_month_usd,
              db.json.dumps(inp.public_metrics), db.json.dumps(inp.private_metrics), inp.pitch_deck_url))
    return {'ok': True, 'slug': inp.slug}

@app.get('/v1/pitching')
def pitching():
    return db.query('SELECT id,session_date,venue,score FROM pitches ORDER BY session_date DESC LIMIT 50', fetch=True)

@app.post('/v1/pitching/submit')
def submit_pitch(project_id: int, venue: str = '', session_date: str = '2027-01-28'):
    db.query('INSERT INTO pitches(project_id,session_date,venue) VALUES(%s,%s,%s)', (project_id, session_date, venue))
    return {'ok': True, 'status': 'submitted'}
