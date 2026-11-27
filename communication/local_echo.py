"""Canal de prueba sin hardware."""
import time

class LocalEcho:
    """In-memory echo for GUI tests; never accesses Bluetooth or a PIC."""
    def __init__(self):
        self.buffer = bytearray()

    @property
    def in_waiting(self):
        return len(self.buffer)

    def write(self, data):
        self.buffer.extend(data)
        return len(data)

    def read(self, size):
        if not self.buffer:
            time.sleep(0.02)
            return b''
        result = bytes(self.buffer[:size])
        del self.buffer[:size]
        return result

    def close(self):
        pass


