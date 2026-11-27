"""Coordina sesión serial y estado. Se usa desde el hilo principal."""
import queue
from communication.serial_worker import SerialWorker
from communication.protocol import encode_command
from .state import SystemState, LinkStatus

class CommunicationController:
    def __init__(self):
        self.state = SystemState()
        self.events = queue.Queue()
        self.worker = None

    @property
    def busy(self):
        return self.worker is not None

    @property
    def stopping(self):
        return self.busy and self.worker.stop_event.is_set()

    @property
    def can_send(self):
        return self.busy and not self.stopping and self.state.status == LinkStatus.OPEN

    def connect(self, port, baud, demo=False):
        if self.busy:
            raise RuntimeError('Ya existe una sesión.')
        if not demo and not port.strip():
            raise ValueError('Selecciona un puerto COM.')
        if baud <= 0:
            raise ValueError('Velocidad inválida.')
        worker = SerialWorker(port, baud, demo, self.events)
        self.state.demo = demo
        self.state.status = LinkStatus.OPENING
        self.worker = worker
        try:
            worker.start()
        except Exception:
            self.worker = None
            self.state.status = LinkStatus.ERROR
            raise

    def disconnect(self):
        if self.worker:
            self.state.status = LinkStatus.CLOSING
            self.worker.stop()

    def send(self, text, mode, ending):
        if not self.can_send:
            raise RuntimeError('El canal no está abierto.')
        self.worker.send(encode_command(text, mode, ending))

    def poll(self, limit=250):
        """Genera eventos ya aplicados al estado, sin bloquear."""
        for _ in range(limit):
            try:
                kind, data, stamp = self.events.get_nowait()
            except queue.Empty:
                break
            if kind == 'open' and not self.stopping:
                self.state.status = LinkStatus.OPEN
            elif kind == 'rx':
                self.state.rx_bytes += len(data)
                self.state.last_rx = stamp
            elif kind == 'tx':
                self.state.tx_bytes += len(data)
            elif kind == 'error':
                self.state.status = LinkStatus.ERROR
            elif kind == 'closed':
                self.worker = None
                if self.state.status != LinkStatus.ERROR:
                    self.state.status = LinkStatus.CLOSED
            yield kind, data, stamp
