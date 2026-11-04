import math
import random
import time
from typing import Dict, Any, List
from app.telemetry.obd.base_adapter import BaseOBDAdapter

class MockAdapter(BaseOBDAdapter):
    """
    High-fidelity vehicle physics simulation adapter.
    Generates realistic, independent telemetry streams per vehicle profile.
    """

    def __init__(self, profile: Dict[str, Any]):
        self.profile = profile
        self.connected = True
        self.step_counter = random.randint(0, 100)
        self.state = 'idle'  # idle, acceleration, cruise, deceleration
        self.state_ticks = 0
        self.current_speed = 0.0
        self.current_rpm = self.profile.get('idle_rpm', 750)
        self.current_temp = self.profile.get('nominal_temp', 90.0)
        self.current_coolant = self.profile.get('nominal_coolant', 88.0)
        self.current_load = 18.0
        self.current_fuel = random.uniform(65.0, 90.0)
        self.current_battery = self.profile.get('charging_battery_12v', 14.4)
        self.current_hv_soc = 82.0 if self.profile.get('has_hv_battery') else None
        self.active_dtcs: List[Dict[str, Any]] = []

    def connect(self) -> bool:
        self.connected = True
        return True

    def disconnect(self) -> None:
        self.connected = False

    def is_connected(self) -> bool:
        return self.connected

    def get_adapter_type(self) -> str:
        return 'SIMULATION'

    def read_telemetry(self) -> Dict[str, Any]:
        """Calculates next physics step for this vehicle."""
        self.step_counter += 1
        self.state_ticks += 1

        # State transition logic every 8-15 ticks
        if self.state_ticks > random.randint(8, 16):
            self.state_ticks = 0
            choices = ['idle', 'acceleration', 'cruise', 'deceleration']
            weights = [0.15, 0.35, 0.35, 0.15]
            self.state = random.choices(choices, weights=weights)[0]

        max_rpm = self.profile.get('max_rpm', 7000)
        idle_rpm = self.profile.get('idle_rpm', 750)
        nominal_temp = self.profile.get('nominal_temp', 90.0)

        # Physics simulation by driving state
        if self.state == 'idle':
            target_rpm = idle_rpm + random.uniform(-25, 35)
            self.current_rpm += (target_rpm - self.current_rpm) * 0.3
            self.current_speed = max(0.0, self.current_speed - 2.5)
            self.current_load = random.uniform(12.0, 22.0)
            self.current_battery = self.profile.get('nominal_battery_12v', 12.6) + random.uniform(0.1, 0.3)

        elif self.state == 'acceleration':
            target_rpm = random.uniform(idle_rpm + 1500, max_rpm - 800)
            self.current_rpm += (target_rpm - self.current_rpm) * 0.25
            self.current_speed = min(180.0, self.current_speed + random.uniform(3.0, 7.5))
            self.current_load = random.uniform(55.0, 88.0)
            self.current_battery = self.profile.get('charging_battery_12v', 14.4) + random.uniform(-0.2, 0.2)
            if self.current_hv_soc is not None:
                self.current_hv_soc = max(15.0, self.current_hv_soc - 0.08)

        elif self.state == 'cruise':
            self.current_rpm = idle_rpm + (self.current_speed * 25.0) + random.uniform(-50, 50)
            self.current_rpm = max(idle_rpm + 400, min(self.current_rpm, max_rpm - 1500))
            self.current_speed += random.uniform(-1.5, 1.5)
            self.current_speed = max(40.0, min(self.current_speed, 140.0))
            self.current_load = random.uniform(28.0, 45.0)
            self.current_battery = self.profile.get('charging_battery_12v', 14.4)

        elif self.state == 'deceleration':
            self.current_speed = max(0.0, self.current_speed - random.uniform(4.0, 8.5))
            self.current_rpm = max(idle_rpm, self.current_rpm - 350)
            self.current_load = random.uniform(8.0, 15.0)
            self.current_battery = self.profile.get('charging_battery_12v', 14.4)
            # Regenerative braking in hybrid
            if self.current_hv_soc is not None:
                self.current_hv_soc = min(98.0, self.current_hv_soc + 0.05)

        # Thermal inertia
        thermal_target = nominal_temp + (self.current_load * 0.12)
        self.current_temp += (thermal_target - self.current_temp) * 0.05
        self.current_coolant = self.current_temp - random.uniform(2.0, 4.5)

        # Fuel consumption (L/100km)
        base_cons = self.profile.get('base_consumption', 9.0)
        if self.current_speed > 5:
            current_cons = (base_cons * (self.current_load / 35.0)) * random.uniform(0.9, 1.1)
        else:
            current_cons = base_cons * 0.4  # idle L/hr approx

        # Fuel depletion
        self.current_fuel = max(5.0, self.current_fuel - 0.005)

        # Tire pressures with temperature offset
        base_psi = self.profile.get('typical_tire_psi', 32.0)
        temp_delta = (self.current_temp - nominal_temp) * 0.05
        psi_fl = base_psi + temp_delta + random.uniform(-0.15, 0.15)
        psi_fr = base_psi + temp_delta + random.uniform(-0.15, 0.15)
        psi_rl = base_psi + temp_delta + random.uniform(-0.15, 0.15)
        psi_rr = 22.0 if getattr(self, 'low_tire_rr', False) else (base_psi + temp_delta + random.uniform(-0.15, 0.15))

        # High-voltage metrics for hybrid
        hv_data = {}
        if self.profile.get('has_hv_battery'):
            nominal_hv = self.profile.get('hv_nominal_voltage', 350.0)
            soc_fraction = (self.current_hv_soc or 80.0) / 100.0
            hv_voltage = nominal_hv * (0.9 + 0.2 * soc_fraction)
            hv_status = 'charging' if self.state == 'deceleration' else ('discharging' if self.state == 'acceleration' else 'standby')
            hv_data = {
                'hv_soc_pct': round(self.current_hv_soc, 1),
                'hv_voltage': round(hv_voltage, 1),
                'charging_status': hv_status
            }

        return {
            'data_source': 'simulated',
            'is_real_obd': False,
            'speed': round(self.current_speed, 1),
            'rpm': int(self.current_rpm),
            'engine_temp': round(self.current_temp, 1),
            'coolant_temp': round(self.current_coolant, 1),
            'engine_load': round(self.current_load, 1),
            'battery_voltage': round(self.current_battery, 2),
            'fuel_level': round(self.current_fuel, 1),
            'current_consumption': round(current_cons, 1),
            'tire_pressure_fl': round(psi_fl, 1),
            'tire_pressure_fr': round(psi_fr, 1),
            'tire_pressure_rl': round(psi_rl, 1),
            'tire_pressure_rr': round(psi_rr, 1),
            **hv_data
        }

    def scan_dtc(self) -> List[Dict[str, Any]]:
        return self.active_dtcs

    def inject_fault(self, code: str, description: str, system: str = 'Powertrain', severity: str = 'warning'):
        self.active_dtcs.append({
            'dtc_code': code,
            'description': description,
            'system': system,
            'severity': severity,
            'status': 'active'
        })

    def clear_dtc(self) -> bool:
        self.active_dtcs = []
        self.low_tire_rr = False
        return True

