import tkinter as tk
from tkinter import ttk
from ..theme import PANEL, BORDER, TEXT, FIELD, MONO, BLUE, CYAN, GREEN, MUTED, RED, label
from tkinter import filedialog, messagebox
from datetime import datetime
from pathlib import Path
from communication.protocol import represent

class TerminalPanel(tk.Frame):
    def __init__(self, parent, on_clear):
        super().__init__(parent, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        self.autoscroll = tk.BooleanVar(self, value=True)
        self.rx_format = tk.StringVar(self, value='Texto')
        self.log_lines = 0
        terminal = self
        toolbar = tk.Frame(terminal, bg=PANEL)
        toolbar.pack(fill='x', padx=13, pady=10)
        label(toolbar, '04   TERMINAL RX / TX', 12, TEXT, True).pack(side='left')
        ttk.Button(toolbar, text='Guardar', command=self.save_log).pack(side='right')
        ttk.Button(toolbar, text='Limpiar', command=on_clear).pack(side='right', padx=6)
        ttk.Checkbutton(toolbar, text='Auto scroll', variable=self.autoscroll).pack(side='right', padx=6)
        display = tk.Frame(terminal, bg=PANEL)
        display.pack(fill='both', expand=True, padx=13, pady=(0, 8))
        self.console = tk.Text(display, bg=FIELD, fg=TEXT, font=(MONO, 11), wrap='char', relief='flat', bd=0,
                               padx=12, pady=10, state='disabled', insertbackground=TEXT, selectbackground=BLUE)
        scrollbar = ttk.Scrollbar(display, orient='vertical', command=self.console.yview)
        self.console.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        self.console.pack(side='left', fill='both', expand=True)
        for tag, color in [('RX', CYAN), ('TX', GREEN), ('SYS', MUTED), ('ERR', RED), ('time', '#8094af')]:
            self.console.tag_configure(tag, foreground=color)
        bottom = tk.Frame(terminal, bg=PANEL)
        bottom.pack(fill='x', padx=13, pady=(0, 10))
        label(bottom, 'Vista RX/TX (nuevos registros)', 9, MUTED).pack(side='left')
        ttk.Combobox(bottom, textvariable=self.rx_format, values=('Texto', 'HEX'), state='readonly', width=8).pack(side='left', padx=8)
        label(bottom, 'Fragmentos de bytes · no necesariamente tramas completas', 9, MUTED).pack(side='right')

    def log(self, direction, value, stamp=None):
        stamp = stamp or datetime.now()
        self.console.configure(state='normal')
        self.console.insert('end', stamp.strftime('%H:%M:%S.%f')[:-3] + '  ', 'time')
        self.console.insert('end', f'{direction:<3}  {value}\n', direction)
        self.log_lines += 1
        if self.log_lines > 5000:
            self.console.delete('1.0', '501.0')
            self.log_lines -= 500
        if self.autoscroll.get():
            self.console.see('end')
        self.console.configure(state='disabled')

    def log_bytes(self, direction, data, stamp):
        self.log(direction, represent(data, self.rx_format.get()), stamp)

    def clear_log(self):
        self.console.configure(state='normal')
        self.console.delete('1.0', 'end')
        self.console.configure(state='disabled')
        self.log_lines = 0

    def save_log(self):
        path = filedialog.asksaveasfilename(defaultextension='.txt', filetypes=[('Registro de texto', '*.txt')],
                                            initialfile=f'terminal_{datetime.now():%Y%m%d_%H%M%S}.txt')
        if path:
            try:
                Path(path).write_text(self.console.get('1.0', 'end-1c'), encoding='utf-8')
            except OSError as exc:
                messagebox.showerror('Guardar registro', str(exc))

