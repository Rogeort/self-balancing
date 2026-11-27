"""Estado independiente de la interfaz gráfica."""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

class LinkStatus(Enum):
    CLOSED = 'closed'
    OPENING = 'opening'
    OPEN = 'open'
    CLOSING = 'closing'
    ERROR = 'error'

@dataclass
class SystemState:
    status: LinkStatus = LinkStatus.CLOSED
    rx_bytes: int = 0
    tx_bytes: int = 0
    last_rx: datetime | None = None
    demo: bool = False

    def reset_counters(self):
        self.rx_bytes = self.tx_bytes = 0
        self.last_rx = None
