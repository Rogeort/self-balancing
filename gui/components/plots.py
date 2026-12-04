"""Gráficas temporales de telemetría."""
import tkinter as tk
from types import SimpleNamespace
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from ..theme import PANEL, BORDER, TEXT, MUTED, GRAPH, DARK

class TelemetryPlots(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=PANEL, highlightbackground=BORDER, highlightthickness=1, highlightcolor=BORDER)
        self.figure = Figure(figsize=(8,5), dpi=100, facecolor=PANEL, layout='constrained')
        self.angle_ax, self.motor_ax = self.figure.subplots(2, 1, sharex=True)
        self.angle, = self.angle_ax.plot([], [], color=GRAPH, linewidth=1.9, label='Ángulo')
        self.left, = self.motor_ax.plot([], [], color=GRAPH, linewidth=1.7, label='Motor izquierdo')
        self.right, = self.motor_ax.plot([], [], color=DARK, linewidth=1.6, linestyle='--', label='Motor derecho')
        for ax, title, unit in [(self.angle_ax, '01   Ángulo de inclinación', 'Ángulo (°)'),
                                (self.motor_ax, '02   Señales de los motores', 'Valor recibido')]:
            ax.set_title(title, loc='left', fontsize=12, fontweight='bold', color=TEXT, pad=9)
            ax.set_ylabel(unit, fontsize=9, color=MUTED)
            ax.set_facecolor(PANEL)
            ax.grid(True, color='#E8E7E1', linewidth=.7)
            ax.set_axisbelow(True)
            ax.axhline(0, color='#A2A29B', linewidth=.8, linestyle=':', zorder=1)
            ax.tick_params(colors=MUTED, labelsize=9, length=0)
            for spine in ax.spines.values():
                spine.set_color(BORDER)
            ax.legend(loc='upper right', frameon=False, fontsize=9, labelcolor=TEXT)
        self.motor_ax.set_xlabel('Tiempo de recepción desde la conexión (s)', fontsize=9, color=MUTED)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.get_tk_widget().configure(highlightthickness=0)
        self.canvas.get_tk_widget().pack(fill='both', expand=True, padx=10, pady=9)
        self.canvas.get_tk_widget().bind('<Map>', lambda _: self.after_idle(self._sync_size), add='+')
        self.update_data([], 15)

    def _sync_size(self):
        # Ajusta el lienzo tras el cambio de DPI de Tk.
        widget = self.canvas.get_tk_widget()
        if widget.winfo_exists():
            self.canvas.resize(SimpleNamespace(width=widget.winfo_width(), height=widget.winfo_height()))

    def update_data(self, history, window):
        end = max(window, history[-1][0]) if history else window
        start = end-window
        visible = [(t, s) for t,s in history if t >= start]
        x = [t for t,s in visible]
        a = [s.angle for t,s in visible]
        l = [s.left for t,s in visible]
        r = [s.right for t,s in visible]
        self.angle.set_data(x,a)
        self.left.set_data(x,l)
        self.right.set_data(x,r)
        self.angle_ax.set_xlim(start,end)
        for ax, values, minimum in [(self.angle_ax,a,1), (self.motor_ax,l+r,10)]:
            low = min([0]+values)
            high = max([0]+values)
            margin = max(minimum, .12*(high-low))
            ax.set_ylim(low-margin,high+margin)
        self.canvas.draw_idle()
