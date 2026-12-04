import time
import unittest
import tkinter as tk
from gui.main_window import Studio

class GuiTests(unittest.TestCase):
    def setUp(self):
        try: self.app=Studio(demo=True)
        except tk.TclError as exc:
            if 'display' in str(exc).lower(): self.skipTest('Sin entorno gráfico')
            raise
    def spin(self, condition):
        deadline=time.monotonic()+5
        while time.monotonic()<deadline:
            self.app.update()
            if condition(): return
            time.sleep(.01)
        self.fail('Tiempo de espera agotado')
    def tearDown(self):
        if hasattr(self,'app'):
            self.app.controller.disconnect()
            self.spin(lambda:not self.app.controller.busy)
            self.app._close_window()
    def test_demo_plot_pause_resume(self):
        a=self.app
        self.spin(lambda:len(a.plots.angle.get_xdata())>=3)
        self.assertNotEqual(a.values['angle'].get(),'—')
        self.assertGreaterEqual(len(a.plots.left.get_xdata()),3)
        a.pause_button.invoke()
        count=a.controller.state.valid
        frozen=len(a.plots.angle.get_xdata())
        self.spin(lambda:a.controller.state.valid>=count+4)
        self.assertEqual(len(a.plots.angle.get_xdata()),frozen)
        a.pause_button.invoke()
        self.spin(lambda:len(a.plots.angle.get_xdata())>frozen)
        a.connection.connect_button.invoke()
        self.spin(lambda:not a.controller.busy)
