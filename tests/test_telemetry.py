from app.telemetry.profiles import VEHICLE_PROFILES, get_profile_for_vehicle
from app.telemetry.obd.mock_adapter import MockAdapter

def test_profiles_exist():
    assert 'BMW M2' in VEHICLE_PROFILES
    assert 'BMW M4' in VEHICLE_PROFILES
    assert 'MINI Cooper S' in VEHICLE_PROFILES
    assert 'BMW M5' in VEHICLE_PROFILES

    m5_profile = VEHICLE_PROFILES['BMW M5']
    assert m5_profile['has_hv_battery'] is True
    assert m5_profile['hv_nominal_voltage'] == 350.0

def test_mock_adapter_step():
    profile = VEHICLE_PROFILES['BMW M2']
    adapter = MockAdapter(profile)
    data = adapter.read_telemetry()

    assert 'speed' in data
    assert 'rpm' in data
    assert 'engine_temp' in data
    assert 'battery_voltage' in data
    assert 'fuel_level' in data
    assert 'tire_pressure_fl' in data
    assert data['data_source'] == 'simulated'
    assert data['is_real_obd'] is False

def test_api_vehicle_telemetry(client):
    res = client.get('/api/vehicles/1/telemetry')
    assert res.status_code == 200
    json_data = res.get_json()
    assert 'telemetry' in json_data
    telemetry = json_data['telemetry']
    assert telemetry['vehicle_id'] == 1
    assert 'engine_temp' in telemetry
    assert 'rpm' in telemetry

def test_api_vehicle_telemetry_history(client):
    res = client.get('/api/vehicles/1/telemetry/history?limit=10')
    assert res.status_code == 200
    json_data = res.get_json()
    assert 'history' in json_data
    assert isinstance(json_data['history'], list)
