import json
from contextlib import contextmanager
import psycopg2
from psycopg2.extras import RealDictCursor
from config import database_url

@contextmanager
def conn():
    c = psycopg2.connect(database_url())
    try:
        yield c
        c.commit()
    except Exception:
        c.rollback()
        raise
    finally:
        c.close()

def query(sql, params=None, fetch=False):
    with conn() as c:
        with c.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            if fetch:
                return [dict(r) for r in cur.fetchall()]
            return cur.rowcount

def one(sql, params=None):
    rows = query(sql, params, fetch=True)
    return rows[0] if rows else None
