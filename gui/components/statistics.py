import tkinter as tk
from tkinter import ttk
from ..theme import BG, MUTED, CYAN, GREEN, TEXT, label, panel

class StatisticsPanel(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self.rx_stat = tk.StringVar(self, value='0 B')
        self.tx_stat = tk.StringVar(self, value='0 B')
        self.rx_time = tk.StringVar(self, value='—')
        stats = self
        for i, (name, var, color) in enumerate((('RECIBIDOS / RX', self.rx_stat, CYAN), ('ENVIADOS / TX', self.tx_stat, GREEN), ('ÚLTIMA RECEPCIÓN', self.rx_time, TEXT))):
            stats.columnconfigure(i, weight=1, uniform='stats')
            card = panel(stats)
            card.grid(row=0, column=i, sticky='nsew', padx=(0, 9 if i < 2 else 0))
            label(card, name, 9, MUTED, True).pack(anchor='w', padx=14, pady=(11, 2))
            label(card, var=var, size=21, color=color, bold=True).pack(anchor='w', padx=14, pady=(0, 11))

    def render(self, state):
        self.rx_stat.set(f'{state.rx_bytes:,} B')
        self.tx_stat.set(f'{state.tx_bytes:,} B')
        self.rx_time.set(state.last_rx.strftime('%H:%M:%S') if state.last_rx else '—')
