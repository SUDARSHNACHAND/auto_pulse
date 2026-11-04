def test_health_endpoints(client):
    res1 = client.get('/health')
    assert res1.status_code == 200
    assert res1.get_json()['status'] == 'healthy'

    res2 = client.get('/api/health')
    assert res2.status_code == 200
    assert res2.get_json()['status'] == 'healthy'

def test_analytics_endpoints(client):
    res = client.get('/api/analytics/garage')
    assert res.status_code == 200
    data = res.get_json()
    assert 'labels' in data
    assert 'health_scores' in data

    v_res = client.get('/api/analytics/vehicles/1')
    assert v_res.status_code == 200
    v_data = v_res.get_json()
    assert 'charts' in v_data

def test_csv_export(client):
    res = client.get('/api/analytics/export')
    assert res.status_code == 200
    assert res.headers['Content-Type'] == 'text/csv; charset=utf-8'
    assert 'AutoPulse Vehicle Health Monitoring Report' in res.get_data(as_text=True)

def test_admin_system_diagnostics(auth_client):
    res = auth_client.get('/api/admin/system')
    assert res.status_code == 200
    data = res.get_json()
    assert data['system_status'] == 'HEALTHY'
    assert 'database_statistics' in data
    assert 'telemetry_engine' in data
