"""Hilo propietario de la conexión. Únicamente lectura de telemetría."""
import threading
import queue
import time
from .demo import DemoSource
try:
    import serial
except ImportError:
    serial = None

class SerialWorker(threading.Thread):
    def __init__(self, port, baud, demo, events):
        super().__init__(daemon=True)
        self.port, self.baud, self.demo = port, baud, demo
        self.events = events
        self.stop_event = threading.Event()

    def emit(self, kind, value=None):
        event = (kind, value, time.monotonic())
        while True:
            try:
                self.events.put(event, timeout=.05)
                return
            except queue.Full:
                if kind == 'rx' and self.stop_event.is_set():
                    return

    def stop(self):
        self.stop_event.set()

    def run(self):
        link = None
        try:
            if self.demo:
                link = DemoSource()
            else:
                if serial is None:
                    raise RuntimeError('Instala pyserial: python -m pip install pyserial')
                link = serial.Serial(self.port, self.baud, bytesize=serial.EIGHTBITS,
                    parity=serial.PARITY_NONE, stopbits=serial.STOPBITS_ONE,
                    timeout=.05, xonxoff=False, rtscts=False, dsrdtr=False)
            if self.stop_event.is_set():
                return
            self.emit('open', 'Simulación' if self.demo else self.port)
            while not self.stop_event.is_set():
                incoming = link.read(min(link.in_waiting or 1, 4096))
                if incoming:
                    self.emit('rx', incoming)
        except Exception as exc:
            self.emit('error', str(exc))
        finally:
            if link is not None:
                try:
                    link.close()
                except Exception as exc:
                    self.emit('error', str(exc))
            self.emit('closed')
