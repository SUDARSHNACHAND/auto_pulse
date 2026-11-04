import logging
from flask import request
from flask_socketio import join_room, leave_room, emit
from app.telemetry.simulator import telemetry_manager

logger = logging.getLogger('autopulse.sockets')

def register_socket_events(socketio):

    @socketio.on('connect')
    def handle_connect():
        logger.info(f"[Socket.IO] Client connected: {request.sid}")
        emit('connection_response', {'status': 'connected', 'sid': request.sid})

    @socketio.on('disconnect')
    def handle_disconnect():
        logger.info(f"[Socket.IO] Client disconnected: {request.sid}")

    @socketio.on('join_vehicle')
    def on_join_vehicle(data):
        vehicle_id = data.get('vehicle_id')
        if not vehicle_id:
            return
        room = f"vehicle_{vehicle_id}"
        join_room(room)
        logger.info(f"[Socket.IO] Client {request.sid} joined room {room}")

        # Send immediate cached telemetry if available
        latest = telemetry_manager.get_latest(int(vehicle_id))
        if latest:
            emit('telemetry_update', latest)
        else:
            emit('telemetry_status', {'vehicle_id': vehicle_id, 'status': 'waiting_for_first_tick'})

    @socketio.on('leave_vehicle')
    def on_leave_vehicle(data):
        vehicle_id = data.get('vehicle_id')
        if not vehicle_id:
            return
        room = f"vehicle_{vehicle_id}"
        leave_room(room)
        logger.info(f"[Socket.IO] Client {request.sid} left room {room}")

    @socketio.on('join_garage')
    def on_join_garage():
        join_room("garage_overview")
        logger.info(f"[Socket.IO] Client {request.sid} joined garage_overview")

    @socketio.on('leave_garage')
    def on_leave_garage():
        leave_room("garage_overview")

    @socketio.on('inject_simulation_event')
    def on_inject_event(data):
        """Allows dashboard to inject fault codes or driving state changes."""
        vehicle_id = data.get('vehicle_id')
        event_type = data.get('event_type')
        if not vehicle_id or not event_type:
            return

        adapter = telemetry_manager.adapters.get(int(vehicle_id))
        if adapter and hasattr(adapter, 'inject_fault'):
            if event_type == 'overheat':
                adapter.current_temp = 118.0
                adapter.inject_fault('P0217', 'Engine Coolant Over-Temperature Condition', 'Powertrain', 'critical')
            elif event_type == 'low_battery':
                adapter.current_battery = 11.2
                adapter.inject_fault('P0562', 'System Voltage Low', 'Electrical', 'warning')
            elif event_type == 'misfire':
                adapter.inject_fault('P0300', 'Random/Multiple Cylinder Misfire Detected', 'Powertrain', 'critical')
            elif event_type == 'low_tire':
                adapter.low_tire_rr = True
                adapter.inject_fault('C0077', 'Low Tire Pressure Detected - Right Rear (22 PSI)', 'Chassis', 'warning')
            elif event_type == 'clear_faults':
                adapter.clear_dtc()
                adapter.low_tire_rr = False
                adapter.current_temp = adapter.profile.get('nominal_temp', 90.0)
            
            emit('event_injected', {'status': 'success', 'event': event_type}, to=f"vehicle_{vehicle_id}")

