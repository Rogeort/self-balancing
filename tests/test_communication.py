import time
import unittest
from unittest.mock import patch, Mock
from communication.protocol import TelemetryDecoder, Sample
from core.controller import CommunicationController
from core.state import LinkStatus

def wait_for(c, predicate, timeout=3):
    end = time.monotonic()+timeout
    while time.monotonic()<end:
        list(c.poll())
        if predicate(): return
        time.sleep(.01)
    raise AssertionError('Tiempo de espera agotado')

class ProtocolTests(unittest.TestCase):
    def test_fragmented_and_multiple(self):
        d=TelemetryDecoder()
        self.assertEqual(d.feed(b'1.5,-2'),[])
        self.assertEqual(d.feed(b',3\r\n-2,5,-6\n'),[Sample(1.5,-2,3),Sample(-2,5,-6)])
    def test_invalid_and_recovery(self):
        d=TelemetryDecoder(max_line=20)
        self.assertEqual(d.feed(b'bad\n1,2\nNaN,1,2\n1,inf,2\n\xff\n'+b'x'*30+b'\n1,2,3\n'),[Sample(1,2,3)])
        self.assertEqual(d.invalid,6)
    def test_blank(self):
        d=TelemetryDecoder()
        self.assertEqual(d.feed(b'\r\n\n'),[])
        self.assertEqual(d.invalid,0)

class ControllerTests(unittest.TestCase):
    def setUp(self): self.c=CommunicationController()
    def tearDown(self):
        self.c.disconnect()
        wait_for(self.c,lambda:not self.c.busy)
    def test_demo_and_reconnect(self):
        for _ in range(2):
            self.c.connect('',9600,True)
            wait_for(self.c,lambda:self.c.state.valid>=3)
            self.assertEqual(self.c.state.status,LinkStatus.OPEN)
            self.assertEqual(self.c.state.invalid,0)
            self.assertGreaterEqual(len(self.c.history),3)
            self.c.disconnect()
            wait_for(self.c,lambda:not self.c.busy)
            self.assertEqual(self.c.state.status,LinkStatus.CLOSED)
    def test_missing_serial(self):
        with patch('communication.serial_worker.serial',None):
            self.c.connect('COM99',9600)
            wait_for(self.c,lambda:not self.c.busy)
            self.assertEqual(self.c.state.status,LinkStatus.ERROR)
    def test_serial_read_only(self):
        link=Mock()
        link.in_waiting=0
        chunks=iter([b'1,2',b',3\n'])
        def read(_):
            time.sleep(.01)
            return next(chunks,b'')
        link.read.side_effect=read
        serial=Mock()
        serial.Serial.return_value=link
        with patch('communication.serial_worker.serial',serial):
            self.c.connect('COM7',9600)
            wait_for(self.c,lambda:self.c.state.valid==1)
            self.assertEqual(self.c.state.latest,Sample(1,2,3))
            self.c.disconnect()
            wait_for(self.c,lambda:not self.c.busy)
        link.write.assert_not_called()
        link.close.assert_called_once()
