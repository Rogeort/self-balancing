"""Compone los paneles y conecta sus callbacks con el controlador."""
import queue
import tkinter as tk
from tkinter import messagebox
from communication.ports import available_ports
from core.controller import CommunicationController
from core.state import LinkStatus
from .theme import BG, PANEL, BORDER, TEXT, MUTED, CYAN, GREEN, RED, AMBER, label, panel, apply_theme
from .components.connection import ConnectionPanel
from .components.status import StatusPanel, QuickTestPanel
from .components.statistics import StatisticsPanel
from .components.terminal import TerminalPanel
from .components.transmission import TransmissionPanel

class Studio(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('PIC Control Studio | Terminal Bluetooth')
        self.geometry('1240x840')
        self.minsize(1050, 790)
        self.configure(bg=BG)
        self.controller = CommunicationController()
        self.closing = False
        apply_theme(self)
        self._build()
        self.refresh_ports()
        self._render()
        self.terminal.log('SYS', 'Terminal lista. No se ha establecido comunicación.')
        self.protocol('WM_DELETE_WINDOW', self._close_window)
        self.after(30, self._poll)

    def _build(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill='x', padx=24, pady=(19, 14))
        brand = tk.Frame(header, bg=BG)
        brand.pack(side='left')
        label(brand, 'PIC CONTROL STUDIO', 21, TEXT, True, bg=BG).pack(anchor='w')
        label(brand, 'INSTRUMENTACIÓN  /  BLUETOOTH SPP  /  TERMINAL SERIAL', 9, MUTED, bg=BG).pack(anchor='w', pady=(3,0))
        label(header, 'V0.2   •   MODULAR', 10, CYAN, True, bg=BG).pack(side='right', pady=8)
        footer = tk.Frame(self, bg=BG)
        footer.pack(side='bottom', fill='x', padx=24, pady=(0,12))
        label(footer, 'FASE 01  /  COMUNICACIÓN', 9, CYAN, True, bg=BG).pack(side='left')
        label(footer, 'Próximas fases: gráficas 2D  ·  control  ·  visualización 3D', 9, MUTED, bg=BG).pack(side='right')
        body = tk.Frame(self, bg=BG)
        body.pack(fill='both', expand=True, padx=24, pady=(0,14))
        body.columnconfigure(0, minsize=275)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)
        side = panel(body)
        side.grid(row=0, column=0, sticky='nsew', padx=(0,14))
        sf = tk.Frame(side, bg=PANEL)
        sf.pack(fill='x', padx=16, pady=16)
        self.connection = ConnectionPanel(sf, self.toggle_connection, self.refresh_ports, self._render)
        self.connection.pack(fill='x')
        tk.Frame(sf, bg=BORDER, height=1).pack(fill='x', pady=18)
        self.status_panel = StatusPanel(sf)
        self.status_panel.pack(fill='x')
        tk.Frame(sf, bg=BORDER, height=1).pack(fill='x', pady=18)
        self.quick_test = QuickTestPanel(sf, lambda: self._send('PING'))
        self.quick_test.pack(fill='x')
        main = tk.Frame(body, bg=BG)
        main.grid(row=0, column=1, sticky='nsew')
        main.columnconfigure(0, weight=1)
        main.rowconfigure(1, weight=1)
        self.stats = StatisticsPanel(main)
        self.stats.grid(row=0, column=0, sticky='ew', pady=(0,12))
        self.terminal = TerminalPanel(main, self.clear_log)
        self.terminal.grid(row=1, column=0, sticky='nsew', pady=(0,12))
        self.transmission = TransmissionPanel(main, self._send)
        self.transmission.grid(row=2, column=0, sticky='ew')

    def refresh_ports(self):
        try:
            self.connection.set_ports(available_ports())
        except Exception as exc:
            self.terminal.log('ERR', f'No se pudieron enumerar los puertos: {exc}')

    def toggle_connection(self):
        c = self.controller
        if c.busy:
            c.disconnect()
        else:
            try:
                c.connect(self.connection.port.get().strip(), int(self.connection.baud.get()), self.connection.mode.get() == 'Eco local')
            except (ValueError, RuntimeError, OSError) as exc:
                self.terminal.log('ERR', str(exc))
                messagebox.showwarning('Conexión', str(exc), parent=self)
        self._render()

    def _render(self):
        c = self.controller
        state = c.state
        statuses = {
            LinkStatus.CLOSED: ('DESCONECTADO', 'Selecciona un puerto COM o el modo Eco local.', MUTED),
            LinkStatus.OPENING: ('CONECTANDO', 'Abriendo el canal de comunicación…', AMBER),
            LinkStatus.OPEN: ('ECO LOCAL ACTIVO', 'Simulación: no hay conexión con el PIC.', CYAN) if state.demo else ('PUERTO ABIERTO', 'COM abierto. Verifica RX/TX para confirmar el enlace con el PIC.', GREEN),
            LinkStatus.CLOSING: ('CERRANDO', 'Esperando el cierre del puerto.', AMBER),
            LinkStatus.ERROR: ('ERROR DE ENLACE', 'Consulta la terminal para conocer el motivo.', RED),
        }
        self.status_panel.update_status(*statuses[state.status])
        self.connection.set_controls(c.busy, c.stopping)
        self.quick_test.set_enabled(c.can_send)
        self.transmission.set_enabled(c.can_send)
        self.stats.render(state)

    def _send(self, preset=None):
        tx = self.transmission
        text = preset if preset is not None else tx.command.get()
        if not text or not self.controller.can_send:
            return
        try:
            self.controller.send(text, 'Texto' if preset is not None else tx.tx_format.get(), tx.ending.get())
        except queue.Full:
            self.terminal.log('ERR', 'Cola TX llena.')
            return
        except (ValueError, RuntimeError) as exc:
            self.terminal.log('ERR', f'Datos inválidos: {exc}')
            return
        if preset is None:
            tx.command.set('')

    def clear_log(self):
        self.terminal.clear_log()
        self.controller.state.reset_counters()
        self._render()

    def _poll(self):
        changed = False
        for kind, data, stamp in self.controller.poll():
            changed = True
            if kind in ('rx','tx'):
                self.terminal.log_bytes(kind.upper(), data, stamp)
            elif kind == 'open':
                self.terminal.log('SYS', f'Canal abierto: {data}', stamp)
            elif kind == 'error':
                self.terminal.log('ERR', data, stamp)
            elif kind == 'closed':
                self.terminal.log('SYS', 'Canal cerrado.', stamp)
        if changed:
            self._render()
        if self.closing and not self.controller.busy:
            self.destroy()
            return
        self.after(30, self._poll)

    def _close_window(self):
        if not self.controller.busy:
            self.destroy()
        else:
            self.closing = True
            self.controller.disconnect()
            self._render()
