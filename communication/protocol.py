"""Decodificador de telemetría: CSV ASCII, una muestra por línea.
Cambiar parse_line() si el firmware utiliza otro contrato.
"""
from dataclasses import dataclass
import math

@dataclass(frozen=True)
class Sample:
    angle: float
    left: float
    right: float


def parse_line(line: bytes) -> Sample:
    fields = line.decode('ascii').strip().split(',')
    if len(fields) != 3:
        raise ValueError('Se esperan tres campos: angulo, motor_izq, motor_der')
    values = tuple(float(field) for field in fields)
    if not all(math.isfinite(v) and abs(v) <= 1e12 for v in values):
        raise ValueError('Valor no finito o fuera del límite de representación')
    return Sample(*values)


class TelemetryDecoder:
    """Reconstruye líneas fragmentadas; descarta líneas largas hasta el siguiente LF."""
    def __init__(self, max_line=256):
        self.max_line = max_line
        self.buffer = bytearray()
        self.discarding = False
        self.invalid = 0

    def feed(self, chunk: bytes) -> list[Sample]:
        samples = []
        for byte in chunk:
            if byte == 10:
                if self.discarding:
                    self.discarding = False
                elif self.buffer.strip():
                    try:
                        samples.append(parse_line(bytes(self.buffer)))
                    except (ValueError, OverflowError):
                        self.invalid += 1
                self.buffer.clear()
            elif not self.discarding:
                if len(self.buffer) >= self.max_line:
                    self.invalid += 1
                    self.buffer.clear()
                    self.discarding = True
                else:
                    self.buffer.append(byte)
        return samples
