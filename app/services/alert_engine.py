import time
import logging
from datetime import datetime, timezone
from typing import Dict, Any, Optional

logger = logging.getLogger('autopulse.alerts')

class AlertEngine:
    """
    Intelligent Alert Engine with state management and notification cooldowns.
    Prevents duplicate spam alerts during real-time telemetry streaming.
    """

    # Track last alert timestamp per (vehicle_id, category)
    _cooldown_cache: Dict[str, float] = {}
    DEFAULT_COOLDOWN = 30.0  # seconds

    # Threshold rules
    THRESHOLDS = {
        'engine_temp_critical': 110.0,
        'engine_temp_warning': 104.0,
        'battery_voltage_critical': 11.6,
        'battery_voltage_warning': 11.9,
        'fuel_level_warning': 15.0,
        'fuel_level_critical': 8.0,
        'engine_load_warning': 88.0,
        'tire_pressure_low': 27.5,
        'tire_pressure_high': 38.0
    }

    @classmethod
    def should_trigger(cls, vehicle_id: int, category: str, cooldown_seconds: float = DEFAULT_COOLDOWN) -> bool:
        key = f"{vehicle_id}_{category}"
        now = time.time()
        last_time = cls._cooldown_cache.get(key, 0.0)
        if now - last_time >= cooldown_seconds:
            cls._cooldown_cache[key] = now
            return True
        return False

    @classmethod
    def evaluate_telemetry(cls, vehicle, telemetry_data: Dict[str, Any]):
        """Evaluates live telemetry and triggers alerts if thresholds are breached."""
        from app.models import db, AlertRecord

        v_id = vehicle.id

        # 1. Engine Overheating
        temp = telemetry_data.get('engine_temp', 90.0)
        if temp >= cls.THRESHOLDS['engine_temp_critical']:
            if cls.should_trigger(v_id, 'engine_overheating'):
                cls._create_alert(
                    v_id, 'engine', 'critical',
                    'Engine Overheating Warning',
                    f"Engine temperature reached critical level: {temp}°C (Safe limit: 104°C)."
                )
        elif temp >= cls.THRESHOLDS['engine_temp_warning']:
            if cls.should_trigger(v_id, 'engine_temp_warning'):
                cls._create_alert(
                    v_id, 'engine', 'warning',
                    'Elevated Engine Temperature',
                    f"Engine temperature is elevated at {temp}°C."
                )

        # 2. Battery Voltage
        voltage = telemetry_data.get('battery_voltage', 12.6)
        if voltage <= cls.THRESHOLDS['battery_voltage_critical']:
            if cls.should_trigger(v_id, 'battery_critical'):
                cls._create_alert(
                    v_id, 'battery', 'critical',
                    'Critically Low Battery Voltage',
                    f"12V Auxiliary battery voltage dropped to {voltage}V. Alternator/charging fault."
                )
        elif voltage <= cls.THRESHOLDS['battery_voltage_warning']:
            if cls.should_trigger(v_id, 'battery_warning'):
                cls._create_alert(
                    v_id, 'battery', 'warning',
                    'Low Battery Voltage',
                    f"12V Battery voltage is low at {voltage}V."
                )

        # 3. Fuel Level
        fuel = telemetry_data.get('fuel_level', 50.0)
        if fuel <= cls.THRESHOLDS['fuel_level_critical']:
            if cls.should_trigger(v_id, 'fuel_critical'):
                cls._create_alert(
                    v_id, 'fuel', 'critical',
                    'Low Fuel Warning',
                    f"Fuel level is critically low at {fuel}%. Refueling required immediately."
                )
        elif fuel <= cls.THRESHOLDS['fuel_level_warning']:
            if cls.should_trigger(v_id, 'fuel_warning'):
                cls._create_alert(
                    v_id, 'fuel', 'warning',
                    'Fuel Reserve Active',
                    f"Fuel level has dropped to {fuel}%."
                )

        # 4. Engine Load
        load = telemetry_data.get('engine_load', 20.0)
        if load >= cls.THRESHOLDS['engine_load_warning']:
            if cls.should_trigger(v_id, 'engine_load'):
                cls._create_alert(
                    v_id, 'high_load', 'warning',
                    'High Engine Load Detected',
                    f"Engine operating under continuous heavy load ({load}%)."
                )

        # 5. Tire Pressure
        tires = [
            ('Front Left', telemetry_data.get('tire_pressure_fl', 32.0)),
            ('Front Right', telemetry_data.get('tire_pressure_fr', 32.0)),
            ('Rear Left', telemetry_data.get('tire_pressure_rl', 32.0)),
            ('Rear Right', telemetry_data.get('tire_pressure_rr', 32.0))
        ]
        for position, psi in tires:
            if psi <= cls.THRESHOLDS['tire_pressure_low']:
                if cls.should_trigger(v_id, f"tire_low_{position}"):
                    cls._create_alert(
                        v_id, 'tire', 'warning',
                        f"Low Tire Pressure ({position})",
                        f"{position} tire pressure is {psi} PSI (Target: 32 PSI)."
                    )
                break

    @classmethod
    def _create_alert(cls, vehicle_id: int, category: str, priority: str, title: str, message: str):
        from app.models import db, AlertRecord
        try:
            alert = AlertRecord(
                vehicle_id=vehicle_id,
                category=category,
                priority=priority,
                title=title,
                message=message,
                status='active',
                triggered_at=datetime.now(timezone.utc)
            )
            db.session.add(alert)
            db.session.commit()
            logger.info(f"[AlertEngine] Triggered {priority.upper()} alert for Vehicle {vehicle_id}: {title}")
        except Exception as e:
            db.session.rollback()
            logger.error(f"[AlertEngine] Failed to save alert: {e}")
