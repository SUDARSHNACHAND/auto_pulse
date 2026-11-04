from app.services.alert_engine import AlertEngine

def test_alert_cooldown_anti_spam():
    v_id = 99
    cat = 'engine_overheating'
    # First trigger should succeed
    assert AlertEngine.should_trigger(v_id, cat, cooldown_seconds=10.0) is True
    # Immediate second check should be blocked by cooldown
    assert AlertEngine.should_trigger(v_id, cat, cooldown_seconds=10.0) is False

def test_alerts_api(client, auth_client):
    res = client.get('/api/alerts')
    assert res.status_code == 200
    data = res.get_json()
    assert 'alerts' in data
    assert 'active_count' in data

    if data['alerts']:
        alert_id = data['alerts'][0]['id']
        ack_res = auth_client.patch(f'/api/alerts/{alert_id}/acknowledge')
        assert ack_res.status_code == 200
        assert ack_res.get_json()['alert']['status'] == 'acknowledged'

        res_res = auth_client.patch(f'/api/alerts/{alert_id}/resolve')
        assert res_res.status_code == 200
        assert res_res.get_json()['alert']['status'] == 'resolved'
