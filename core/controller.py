"""Coordina el hilo de recepción y el decodificador; sin dependencias de Tk."""
import queue
from collections import deque
from communication.serial_worker import SerialWorker
from communication.protocol import TelemetryDecoder
from .state import SystemState, LinkStatus

class CommunicationController:
    def __init__(self):
        self.state = SystemState()
        self.events = queue.Queue(maxsize=512)
        self.worker = None
        self.decoder = TelemetryDecoder()
        self.history = deque(maxlen=12000)
        self.origin = None

    @property
    def busy(self):
        return self.worker is not None

    @property
    def stopping(self):
        return self.busy and self.worker.stop_event.is_set()

    def connect(self, port, baud, demo=False):
        if self.busy:
            raise RuntimeError('Ya existe una sesión.')
        if not demo and not port.strip():
            raise ValueError('Selecciona un puerto COM.')
        if baud <= 0:
            raise ValueError('Velocidad inválida.')
        self.state = SystemState(status=LinkStatus.OPENING, demo=demo)
        self.decoder = TelemetryDecoder()
        self.history.clear()
        self.origin = None
        self.worker = SerialWorker(port, baud, demo, self.events)
        try:
            self.worker.start()
        except Exception:
            self.worker = None
            self.state.status = LinkStatus.ERROR
            raise

    def disconnect(self):
        if self.worker:
            self.state.status = LinkStatus.CLOSING
            self.worker.stop()

    def poll(self, limit=250):
        for _ in range(limit):
            try:
                kind, data, stamp = self.events.get_nowait()
            except queue.Empty:
                break
            if kind == 'open':
                self.origin = stamp
                if not self.stopping:
                    self.state.status = LinkStatus.OPEN
            elif kind == 'rx':
                self.state.rx_bytes += len(data)
                self.state.last_rx = stamp
                for sample in self.decoder.feed(data):
                    self.state.valid += 1
                    self.state.latest = sample
                    self.state.last_sample = stamp
                    self.history.append((stamp - self.origin, sample))
                self.state.invalid = self.decoder.invalid
            elif kind == 'error':
                self.state.status = LinkStatus.ERROR
                self.state.error = data
            elif kind == 'closed':
                self.worker = None
                if self.state.status != LinkStatus.ERROR:
                    self.state.status = LinkStatus.CLOSED
            yield kind, data, stamp
