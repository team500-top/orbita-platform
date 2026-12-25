import os

def env(name, default=''):
    return os.environ.get(name, default)

def database_url():
    return env('DATABASE_URL', 'postgresql://orbita:orbita@orbita-db:5432/orbita')

def internal_token():
    return env('INTERNAL_TOKEN', '')

def ncide_api_key():
    return env('NCIDE_API_KEY', '')
