import tkinter as tk
from tkinter import ttk
from ..theme import PANEL, TEXT, MUTED, label

class ConnectionPanel(tk.Frame):
    def __init__(self, parent, on_toggle, on_scan, on_mode):
        super().__init__(parent, bg=PANEL)
        self.port = tk.StringVar(self)
        self.baud = tk.StringVar(self, value='9600')
        self.mode = tk.StringVar(self, value='Bluetooth / COM')
        sf = self
        label(sf, 'CONEXIÓN', 12, TEXT, True).pack(anchor='w', pady=(0, 8))
        label(sf, 'Fuente de datos', 10, MUTED).pack(anchor='w')
        self.mode_box = ttk.Combobox(sf, textvariable=self.mode, values=('Bluetooth / COM', 'Simulación'), state='readonly')
        self.mode_box.pack(fill='x', pady=(3, 7))
        self.mode_box.bind('<<ComboboxSelected>>', lambda _: on_mode())
        label(sf, 'Puerto virtual', 10, MUTED).pack(anchor='w')
        row = tk.Frame(sf, bg=PANEL)
        row.pack(fill='x', pady=(3, 7))
        self.port_box = ttk.Combobox(row, textvariable=self.port, width=12)
        self.port_box.pack(side='left', fill='x', expand=True)
        self.scan_button = ttk.Button(row, text='Actualizar', command=on_scan, width=9)
        self.scan_button.pack(side='left', padx=(6, 0))
        label(sf, 'Velocidad serial (bps)', 10, MUTED).pack(anchor='w')
        self.baud_box = ttk.Combobox(sf, textvariable=self.baud, values=('1200','2400','4800','9600','19200','38400','57600','115200'), state='readonly')
        self.baud_box.pack(fill='x', pady=(3, 5))
        label(sf, '8 bits  ·  Sin paridad  ·  1 stop', 9, MUTED).pack(anchor='w', pady=(0, 8))
        self.connect_button = ttk.Button(sf, text='Conectar', style='Accent.TButton', command=on_toggle)
        self.connect_button.pack(fill='x')

    def set_ports(self, ports):
        self.port_box['values'] = ports
        if not self.port.get() and ports:
            self.port.set(ports[0])

    def set_controls(self, busy, stopping):
        local = self.mode.get() == 'Simulación'
        self.mode_box.configure(state='disabled' if busy else 'readonly')
        self.port_box.configure(state='disabled' if busy or local else 'normal')
        self.baud_box.configure(state='disabled' if busy or local else 'readonly')
        self.scan_button.configure(state='disabled' if busy or local else 'normal')
        self.connect_button.configure(text='Cerrando…' if stopping else ('Desconectar' if busy else 'Conectar'), state='disabled' if stopping else 'normal')
