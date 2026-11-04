def test_get_maintenance(client):
    res = client.get('/api/vehicles/1/maintenance')
    assert res.status_code == 200
    records = res.get_json()
    assert isinstance(records, list)

def test_maintenance_lifecycle(auth_client):
    # Create
    create_res = auth_client.post('/api/vehicles/1/maintenance', json={
        'title': 'Brake Fluid Flush',
        'service_type': 'brakes',
        'mileage_at_service': 12000.0,
        'cost': 180.0,
        'due_date': '2026-12-01',
        'status': 'scheduled'
    })
    assert create_res.status_code == 201
    m = create_res.get_json()['maintenance']
    m_id = m['id']

    # Complete
    comp_res = auth_client.post(f'/api/maintenance/{m_id}/complete', json={'cost': 195.0})
    assert comp_res.status_code == 200
    assert comp_res.get_json()['maintenance']['status'] == 'completed'

    # Delete
    del_res = auth_client.delete(f'/api/maintenance/{m_id}')
    assert del_res.status_code == 200
