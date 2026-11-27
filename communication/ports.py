"""Enumeración de puertos del sistema."""
try:
    from serial.tools import list_ports
except ImportError:
    list_ports = None

def available_ports():
    return sorted(p.device for p in list_ports.comports()) if list_ports else []
