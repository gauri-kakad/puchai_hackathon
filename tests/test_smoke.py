import requests
def test_index():
    r = requests.get('http://localhost:8000/')
    assert r.status_code in (200, 307)
def test_pantry_add_list():
    r=requests.post('http://localhost:8000/pantry/add', json={'name':'onion','qty':2,'unit':'pcs'})
    assert r.status_code==200
    r2=requests.get('http://localhost:8000/pantry/list')
    assert r2.status_code==200
