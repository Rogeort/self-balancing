"""Estado de conexión y contadores de recepción por sesión."""
from dataclasses import dataclass
from enum import Enum
from communication.protocol import Sample

class LinkStatus(Enum):
    CLOSED = 'closed'
    OPENING = 'opening'
    OPEN = 'open'
    CLOSING = 'closing'
    ERROR = 'error'

@dataclass
class SystemState:
    status: LinkStatus = LinkStatus.CLOSED
    demo: bool = False
    rx_bytes: int = 0
    valid: int = 0
    invalid: int = 0
    last_rx: float | None = None
    last_sample: float | None = None
    latest: Sample | None = None
    error: str = ''
