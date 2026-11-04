def test_get_preloaded_vehicles(client):
    res = client.get('/api/vehicles')
    assert res.status_code == 200
    vehicles = res.get_json()
    assert len(vehicles) >= 4

    models = [v['model'] for v in vehicles]
    assert any('M2' in m for m in models)
    assert any('M4' in m for m in models)
    assert any('Cooper' in m for m in models)
    assert any('M5' in m for m in models)

def test_get_single_vehicle(client):
    res = client.get('/api/vehicles/1')
    assert res.status_code == 200
    v = res.get_json()
    assert v['id'] == 1
    assert 'vin' in v
    assert 'license_plate' in v

def test_create_and_delete_vehicle(auth_client):
    create_res = auth_client.post('/api/vehicles', json={
        'make': 'BMW',
        'model': 'M3 CS',
        'year': 2024,
        'vin': 'WBS33AY05R9TEST01',
        'license_plate': 'M-CS 3030',
        'engine_type': '3.0L S58 TwinTurbo',
        'engine_displacement': 3.0,
        'transmission': '8-Speed M Steptronic',
        'powertrain_type': 'petrol',
        'mileage': 1200.0
    })
    assert create_res.status_code == 201
    created = create_res.get_json()['vehicle']
    v_id = created['id']

    # Update
    update_res = auth_client.put(f'/api/vehicles/{v_id}', json={
        'health_percentage': 99
    })
    assert update_res.status_code == 200
    assert update_res.get_json()['vehicle']['health_percentage'] == 99

    # Delete
    del_res = auth_client.delete(f'/api/vehicles/{v_id}')
    assert del_res.status_code == 200

    # Ensure gone
    get_res = auth_client.get(f'/api/vehicles/{v_id}')
    assert get_res.status_code == 404

def test_vehicle_selection_endpoint(client):
    res = client.post('/api/vehicles/select/1')
    assert res.status_code == 200
    data = res.get_json()
    assert data['selected_vehicle']['id'] == 1
