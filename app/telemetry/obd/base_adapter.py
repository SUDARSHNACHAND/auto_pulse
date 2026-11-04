from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional

class BaseOBDAdapter(ABC):
    """
    Abstract Base Class for vehicle OBD-II and CAN-bus telemetry adapters.
    Enables pluggable physical ELM327 / CAN interfaces or mock simulation.
    """

    @abstractmethod
    def connect(self) -> bool:
        """Establish connection to OBD-II adapter or ECU."""
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """Gracefully close the hardware interface."""
        pass

    @abstractmethod
    def is_connected(self) -> bool:
        """Returns True if interface is active and receiving heartbeats."""
        pass

    @abstractmethod
    def get_adapter_type(self) -> str:
        """Returns adapter classification: 'SIMULATION', 'ELM327_BLUETOOTH', 'CAN_BUS'."""
        pass

    @abstractmethod
    def read_telemetry(self) -> Dict[str, Any]:
        """
        Query standard PIDs and return normalized telemetry dictionary.
        Returns keys: speed, rpm, engine_temp, coolant_temp, engine_load,
                      battery_voltage, fuel_level, current_consumption,
                      tire_pressure, is_real_obd.
        """
        pass

    @abstractmethod
    def scan_dtc(self) -> List[Dict[str, Any]]:
        """Query Mode 03 / Mode 07 for Diagnostic Trouble Codes."""
        pass

    @abstractmethod
    def clear_dtc(self) -> bool:
        """Send Mode 04 clear diagnostic trouble codes command."""
        pass
