import time
import unittest
from unittest.mock import patch
from communication.protocol import encode_command, represent
from core.controller import CommunicationController
from core.state import LinkStatus

def wait_for(controller, predicate, timeout=3):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        list(controller.poll())
        if predicate():
            return
        time.sleep(.01)
    raise AssertionError('Tiempo de espera agotado')

class ProtocolTests(unittest.TestCase):
    def test_ascii_and_endings(self):
        for ending, expected in [('Ninguna', b'PING'), ('LF (\\n)', b'PING\n'), ('CR (\\r)', b'PING\r'), ('CRLF (\\r\\n)', b'PING\r\n')]:
            self.assertEqual(encode_command('PING', 'Texto', ending), expected)

    def test_hex(self):
        self.assertEqual(encode_command('00 FF 0A', 'HEX', 'Ninguna'), b'\x00\xff\n')
        self.assertEqual(represent(b'\x00\xff\n', 'HEX'), '00 FF 0A')
        self.assertEqual(represent(b'A\n\xff'), r'A\n\xFF')

    def test_invalid(self):
        for text, mode in [('GG','HEX'), ('ñ','Texto'), ('','Texto'), ('x'*4097,'Texto')]:
            with self.assertRaises(ValueError):
                encode_command(text, mode)

class ControllerTests(unittest.TestCase):
    def setUp(self):
        self.c = CommunicationController()

    def tearDown(self):
        self.c.disconnect()
        wait_for(self.c, lambda: not self.c.busy)

    def test_echo_and_reconnect(self):
        for _ in range(2):
            self.c.connect('', 9600, True)
            wait_for(self.c, lambda: self.c.can_send)
            self.c.send('PING', 'Texto', 'LF (\\n)')
            self.c.send('00 FF', 'HEX', 'Ninguna')
            wait_for(self.c, lambda: self.c.state.rx_bytes == 7 and self.c.state.tx_bytes == 7)
            self.assertIsNotNone(self.c.state.last_rx)
            self.c.disconnect()
            wait_for(self.c, lambda: not self.c.busy)
            self.assertEqual(self.c.state.status, LinkStatus.CLOSED)
            self.c.state.reset_counters()

    def test_missing_serial_error(self):
        with patch('communication.serial_worker.serial', None):
            self.c.connect('COM99', 9600)
            wait_for(self.c, lambda: not self.c.busy)
            self.assertEqual(self.c.state.status, LinkStatus.ERROR)
            self.assertFalse(self.c.can_send)

    def test_send_disconnected(self):
        with self.assertRaises(RuntimeError):
            self.c.send('PING', 'Texto', 'Ninguna')
