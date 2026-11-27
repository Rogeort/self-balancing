"""Hilo propietario del puerto; nunca accede a Tkinter."""
import queue
import threading
from datetime import datetime
from .local_echo import LocalEcho
try:
    import serial
except ImportError:
    serial = None

class SerialWorker(threading.Thread):
    """The only thread owning the port. No Tkinter calls here."""
    def __init__(self, port, baud, demo, events):
        super().__init__(daemon=True)
        self.port, self.baud, self.demo = port, baud, demo
        self.events = events
        self.outgoing = queue.Queue(maxsize=128)
        self.stop_event = threading.Event()

    def emit(self, kind, value=None):
        self.events.put((kind, value, datetime.now()))

    def send(self, payload):
        self.outgoing.put_nowait(payload)

    def stop(self):
        self.stop_event.set()

    def run(self):
        link = None
        try:
            if self.demo:
                link = LocalEcho()
            else:
                if serial is None:
                    raise RuntimeError('Instala PySerial: python -m pip install pyserial')
                link = serial.Serial(self.port, self.baud, bytesize=serial.EIGHTBITS,
                                     parity=serial.PARITY_NONE, stopbits=serial.STOPBITS_ONE,
                                     timeout=0.05, write_timeout=0.5,
                                     xonxoff=False, rtscts=False, dsrdtr=False)
            if self.stop_event.is_set():
                return
            self.emit('open', 'Eco local' if self.demo else self.port)
            while not self.stop_event.is_set():
                # Limit each TX batch so incoming data is not starved.
                for _ in range(8):
                    if self.stop_event.is_set():
                        break
                    try:
                        payload = self.outgoing.get_nowait()
                    except queue.Empty:
                        break
                    count = link.write(payload)
                    if count:
                        self.emit('tx', payload[:count])
                    if count != len(payload):
                        raise IOError(f'Escritura incompleta: {count}/{len(payload)} bytes')
                if self.stop_event.is_set():
                    break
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
                    self.emit('error', f'Error al cerrar: {exc}')
            self.emit('closed')


