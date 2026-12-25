import sys, os
sys.path.insert(0, os.path.abspath('services/office-api'))
from registry import SERVICES, OKR

def test_service_registry():
    assert len(SERVICES) == 25
    assert len({s[0] for s in SERVICES}) == 25
    assert all(s[2] in ('O1','O2','O3','O4') for s in SERVICES)

def test_okr_traceability():
    assert len(OKR) == 12
    assert any(o[0]=='O1' and o[3]=='110350 USD' for o in OKR)
    assert any(o[0]=='O1' and o[3]=='≤ 50000 RUB' for o in OKR)
    assert any(o[0]=='O1' and o[3]=='≤ 4 ч/день' for o in OKR)

def test_schedule_absolute_dates():
    start = __import__('datetime').date(2027,1,11)
    assert start.weekday() == 0
    assert __import__('datetime').date(2027,1,10).weekday() == 6  # воскресенье нерабочее
