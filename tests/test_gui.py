"""Prueba de integración; requiere escritorio o servidor X virtual."""
import time
import unittest
import tkinter as tk
from gui.main_window import Studio

class GuiTests(unittest.TestCase):
    def setUp(self):
        try:
            self.app = Studio()
        except tk.TclError as exc:
            if 'display' in str(exc).lower():
                self.skipTest('No hay entorno gráfico')
            raise

    def spin(self, condition):
        deadline = time.monotonic()+3
        while time.monotonic()<deadline:
            self.app.update()
            if condition(): return
            time.sleep(.01)
        self.fail('Tiempo de espera agotado')

    def tearDown(self):
        if hasattr(self,'app'):
            self.app.controller.disconnect()
            self.spin(lambda: not self.app.controller.busy)
            self.app.destroy()

    def test_widgets_echo(self):
        a = self.app
        a.connection.mode.set('Eco local')
        a.connection.mode_box.event_generate('<<ComboboxSelected>>')
        a.connection.connect_button.invoke()
        self.spin(lambda: a.controller.can_send)
        a.quick_test.ping_button.invoke()
        self.spin(lambda: a.stats.rx_stat.get() == '5 B')
        self.assertIn(r'PING\n', a.terminal.console.get('1.0','end'))
        a.transmission.tx_format.set('HEX')
        a.transmission.ending.set('Ninguna')
        a.transmission.command.set('00 FF')
        a.terminal.rx_format.set('HEX')
        a.transmission.send_button.invoke()
        self.spin(lambda: a.stats.rx_stat.get() == '7 B')
        self.assertIn('00 FF', a.terminal.console.get('1.0','end'))
        a.clear_log()
        self.assertEqual(a.stats.rx_stat.get(), '0 B')
        a.connection.connect_button.invoke()
        self.spin(lambda: not a.controller.busy)
