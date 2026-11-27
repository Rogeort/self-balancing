import tkinter as tk
from tkinter import ttk
from ..theme import PANEL, BORDER, TEXT, MUTED, MONO, label
from communication.protocol import ENDINGS

class TransmissionPanel(tk.Frame):
    def __init__(self, parent, on_send):
        super().__init__(parent, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        self.command = tk.StringVar(self)
        self.tx_format = tk.StringVar(self, value='Texto')
        self.ending = tk.StringVar(self, value='LF (\\n)')
        send = self
        send_top = tk.Frame(send, bg=PANEL)
        send_top.pack(fill='x', padx=13, pady=(11, 8))
        label(send_top, '05   TRANSMISIÓN', 12, TEXT, True).pack(side='left')
        opts = tk.Frame(send_top, bg=PANEL)
        opts.pack(side='right')
        label(opts, 'Formato', 9, MUTED).pack(side='left', padx=(0, 5))
        ttk.Combobox(opts, textvariable=self.tx_format, values=('Texto', 'HEX'), state='readonly', width=7).pack(side='left')
        label(opts, 'Terminación', 9, MUTED).pack(side='left', padx=(12, 5))
        ttk.Combobox(opts, textvariable=self.ending, values=tuple(ENDINGS), state='readonly', width=13).pack(side='left')
        send_row = tk.Frame(send, bg=PANEL)
        send_row.pack(fill='x', padx=13, pady=(0, 12))
        self.command_entry = ttk.Entry(send_row, textvariable=self.command, font=(MONO, 11))
        self.command_entry.pack(side='left', fill='x', expand=True)
        self.command_entry.bind('<Return>', lambda _: on_send())
        self.send_button = ttk.Button(send_row, text='Enviar  →', style='Accent.TButton', command=on_send)
        self.send_button.pack(side='left', padx=(10, 0))

    def set_enabled(self, enabled):
        for widget in (self.command_entry, self.send_button):
            widget.configure(state='normal' if enabled else 'disabled')
