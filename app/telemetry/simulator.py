import time
import threading
import logging
from collections import deque
from datetime import datetime, timezone
from typing import Dict, Any, Optional

from app.telemetry.profiles import get_profile_for_vehicle
from app.telemetry.obd.mock_adapter import MockAdapter
from app.telemetry.obd.elm327_adapter import ELM327Adapter
from app.telemetry.obd.base_adapter import BaseOBDAdapter

logger = logging.getLogger('autopulse.telemetry')

class TelemetryManager:
    """
    Central telemetry coordinator for all vehicles in the garage.
    Maintains independent stream adapters, buffer caches, and Socket.IO dispatchers.
    """

    def __init__(self, app=None, socketio=None):
        self.app = app
        self.socketio = socketio
        self.adapters: Dict[int, BaseOBDAdapter] = {}
        self.history_buffers: Dict[int, deque] = {}
        self.running = False
        self.worker_thread: Optional[threading.Thread] = None
        self.interval = 1.5
        self.db_save_counter = 0

    def init_app(self, app, socketio):
        self.app = app
        self.socketio = socketio
        self.interval = app.config.get('TELEMETRY_INTERVAL', 1.5)

    def get_or_create_adapter(self, vehicle) -> BaseOBDAdapter:
        """Returns isolated adapter instance for specific vehicle."""
        if vehicle.id not in self.adapters:
            # Check configured mode
            mode = self.app.config.get('OBD_MODE', 'SIMULATION') if self.app else 'SIMULATION'
            if mode == 'REAL_OBD2':
                adapter = ELM327Adapter()
            else:
                profile = get_profile_for_vehicle(vehicle)
                adapter = MockAdapter(profile)
            self.adapters[vehicle.id] = adapter
            self.history_buffers[vehicle.id] = deque(maxlen=100)
        return self.adapters[vehicle.id]

    def remove_vehicle(self, vehicle_id: int):
        if vehicle_id in self.adapters:
            del self.adapters[vehicle_id]
        if vehicle_id in self.history_buffers:
            del self.history_buffers[vehicle_id]

    def get_latest(self, vehicle_id: int) -> Optional[Dict[str, Any]]:
        buf = self.history_buffers.get(vehicle_id)
        if buf and len(buf) > 0:
            return buf[-1]
        return None

    def get_history(self, vehicle_id: int, limit: int = 50) -> list:
        buf = self.history_buffers.get(vehicle_id)
        if not buf:
            return []
        items = list(buf)
        return items[-limit:]

    def start(self):
        """Starts background telemetry ticker."""
        if self.running:
            return
        self.running = True
        self.worker_thread = threading.Thread(target=self._run_loop, daemon=True)
        self.worker_thread.start()
        logger.info("[TelemetryManager] Background telemetry engine started.")

    def stop(self):
        self.running = False
        if self.worker_thread and self.worker_thread.is_alive():
            self.worker_thread.join(timeout=2.0)
        logger.info("[TelemetryManager] Background telemetry engine stopped.")

    def _run_loop(self):
        """Continuous ticker loop."""
        while self.running:
            try:
                self._tick()
            except Exception as e:
                logger.error(f"[TelemetryManager] Tick error: {e}", exc_info=True)
            time.sleep(self.interval)

    def _tick(self):
        if not self.app:
            return

        with self.app.app_context():
            from app.models import db, Vehicle, VehicleTelemetry
            from app.services.alert_engine import AlertEngine

            vehicles = Vehicle.query.all()
            if not vehicles:
                return

            self.db_save_counter += 1
            # Save to DB every 5 ticks to avoid disk thrashing while keeping live sockets instantaneous
            should_persist = (self.db_save_counter % 5 == 0)

            for vehicle in vehicles:
                try:
                    adapter = self.get_or_create_adapter(vehicle)
                    data = adapter.read_telemetry()
                    data['vehicle_id'] = vehicle.id
                    data['timestamp'] = datetime.now(timezone.utc).isoformat()
                    data['connection_status'] = vehicle.connection_status

                    # Append to vehicle-specific in-memory ring buffer
                    if vehicle.id not in self.history_buffers:
                        self.history_buffers[vehicle.id] = deque(maxlen=100)
                    self.history_buffers[vehicle.id].append(data)

                    # Evaluate alert thresholds with cooldown
                    AlertEngine.evaluate_telemetry(vehicle, data)

                    # Emit via SocketIO to isolated room: f"vehicle_{vehicle.id}"
                    if self.socketio:
                        self.socketio.emit(
                            'telemetry_update',
                            data,
                            to=f"vehicle_{vehicle.id}"
                        )
                        # Also emit summary to global garage overview room
                        self.socketio.emit(
                            'garage_telemetry_summary',
                            {
                                'vehicle_id': vehicle.id,
                                'speed': data['speed'],
                                'rpm': data['rpm'],
                                'engine_temp': data['engine_temp'],
                                'battery_voltage': data['battery_voltage'],
                                'fuel_level': data['fuel_level'],
                                'health_percentage': vehicle.health_percentage,
                                'timestamp': data['timestamp']
                            },
                            to="garage_overview"
                        )

                    # Periodic DB persistence
                    if should_persist:
                        record = VehicleTelemetry(
                            vehicle_id=vehicle.id,
                            speed=data['speed'],
                            rpm=data['rpm'],
                            engine_temp=data['engine_temp'],
                            coolant_temp=data['coolant_temp'],
                            engine_load=data['engine_load'],
                            battery_voltage=data['battery_voltage'],
                            fuel_level=data['fuel_level'],
                            current_consumption=data['current_consumption'],
                            tire_pressure_fl=data['tire_pressure_fl'],
                            tire_pressure_fr=data['tire_pressure_fr'],
                            tire_pressure_rl=data['tire_pressure_rl'],
                            tire_pressure_rr=data['tire_pressure_rr'],
                            data_source=data.get('data_source', 'simulated')
                        )
                        db.session.add(record)
                        vehicle.last_seen = datetime.now(timezone.utc)
                except Exception as ex:
                    logger.warning(f"Error processing telemetry for vehicle {vehicle.id}: {ex}")

            if should_persist:
                try:
                    db.session.commit()
                except Exception as ex:
                    db.session.rollback()
                    logger.error(f"Failed to commit telemetry records: {ex}")

telemetry_manager = TelemetryManager()
