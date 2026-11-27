import tkinter as tk
from tkinter import ttk
from ..theme import PANEL, TEXT, MUTED, FONT, label

class StatusPanel(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=PANEL)
        self.status = tk.StringVar(self, value='DESCONECTADO')
        self.status_detail = tk.StringVar(self, value='Selecciona un puerto COM o el modo Eco local.')
        sf = self
        label(sf, '02   ESTADO DEL ENLACE', 12, TEXT, True).pack(anchor='w', pady=(0, 12))
        self.status_label = label(sf, var=self.status, size=11, color=MUTED, bold=True)
        self.status_label.pack(anchor='w')
        tk.Label(sf, textvariable=self.status_detail, bg=PANEL, fg=MUTED, font=(FONT, 10), justify='left', anchor='w', wraplength=225).pack(fill='x', pady=(6, 0))

    def update_status(self, title, detail, color):
        self.status.set(title)
        self.status_detail.set(detail)
        self.status_label.configure(fg=color)

class QuickTestPanel(tk.Frame):
    def __init__(self, parent, on_ping):
        super().__init__(parent, bg=PANEL)
        sf = self
        label(sf, '03   PRUEBA RÁPIDA', 12, TEXT, True).pack(anchor='w', pady=(0, 9))
        tk.Label(sf, text='Envía PING y verifica la respuesta del firmware en la terminal. Eco local devuelve los mismos bytes.', bg=PANEL, fg=MUTED, font=(FONT, 10), wraplength=225, justify='left').pack(anchor='w', pady=(0, 10))
        self.ping_button = ttk.Button(sf, text='Enviar PING', command=on_ping)
        self.ping_button.pack(fill='x')

    def set_enabled(self, enabled):
        self.ping_button.configure(state='normal' if enabled else 'disabled')
