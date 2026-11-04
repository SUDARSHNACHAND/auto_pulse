def test_get_diagnostics(client):
    res = client.get('/api/vehicles/1/diagnostics')
    assert res.status_code == 200
    data = res.get_json()
    assert 'vehicle' in data
    assert 'dtcs' in data
    assert 'dtc_count' in data

def test_clear_and_scan_diagnostics(client):
    # Scan
    scan_res = client.post('/api/vehicles/1/diagnostics/scan')
    assert scan_res.status_code == 200

    # Clear
    clear_res = client.post('/api/vehicles/1/diagnostics/clear')
    assert clear_res.status_code == 200
    assert 'cleared_count' in clear_res.get_json()
