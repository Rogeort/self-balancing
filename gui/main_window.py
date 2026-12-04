"""Panel de instrumentación pasivo para el robot autoequilibrado."""
import time
import tkinter as tk
from tkinter import ttk, messagebox
from communication.ports import available_ports
from core.controller import CommunicationController
from core.state import LinkStatus
from .theme import BG, PANEL, BORDER, TEXT, MUTED, GOLD, YELLOW, DARK, GREEN, RED, label, panel, apply_theme
from .components.connection import ConnectionPanel
from .components.plots import TelemetryPlots

class Studio(tk.Tk):
    def __init__(self, demo=False):
        super().__init__()
        self.title('Self-balancing | Monitor de telemetría')
        self.geometry('1220x780')
        self.minsize(980, 690)
        self.configure(bg=BG)
        self.controller = CommunicationController()
        self.closing = False
        self.paused = False
        self.dirty = True
        self.last_draw = 0
        self.job = None
        apply_theme(self)
        self._build()
        self.refresh_ports()
        self._render()
        self.protocol('WM_DELETE_WINDOW', self._close_window)
        self.job = self.after(40, self._poll)
        if demo:
            self.connection.mode.set('Simulación')
            self.toggle_connection()

    def _build(self):
        header = tk.Frame(self, bg=BG)
        header.pack(fill='x', padx=22, pady=(17,12))
        tk.Frame(header, bg=YELLOW, width=6).pack(side='left', fill='y', padx=(0,12))
        brand = tk.Frame(header, bg=BG)
        brand.pack(side='left')
        label(brand, 'SELF-BALANCING', 9, GOLD, True, bg=BG).pack(anchor='w')
        label(brand, 'Monitor de telemetría', 23, TEXT, True, bg=BG).pack(anchor='w')
        label(header, 'BLUETOOTH SPP  /  SOLO RECEPCIÓN', 10, MUTED, True, bg=BG).pack(side='right', anchor='s', pady=4)
        footer = tk.Frame(self,bg=BG)
        footer.pack(side='bottom',fill='x',padx=22,pady=(0,10))
        self.footer = tk.StringVar(value='Sin conexión')
        label(footer,var=self.footer,color=MUTED,size=9,bg=BG).pack(side='left')
        label(footer,'INSTRUMENTACIÓN   /   ROBOT AUTOEQUILIBRADO',9,MUTED,bg=BG).pack(side='right')
        body = tk.Frame(self,bg=BG)
        body.pack(fill='both', expand=True,padx=22,pady=(0,10))
        body.columnconfigure(0,minsize=246)
        body.columnconfigure(1,weight=1)
        body.rowconfigure(0,weight=1)
        sidebar = panel(body)
        sidebar.grid(row=0,column=0,sticky='nsew',padx=(0,14))
        sf = tk.Frame(sidebar,bg=PANEL)
        sf.pack(fill='both',expand=True,padx=15,pady=15)
        self.connection = ConnectionPanel(sf,self.toggle_connection,self.refresh_ports,self._render)
        self.connection.pack(fill='x')
        self._separator(sf)
        label(sf,'ESTADO DEL ENLACE',10,TEXT,True).pack(anchor='w')
        self.link_label = label(sf,'Desconectado',14,MUTED,True)
        self.link_label.pack(anchor='w',pady=(6,3))
        self.info = tk.Label(sf,text='',font=('Segoe UI',9),fg=MUTED,bg=PANEL,wraplength=208,justify='left',anchor='w')
        self.info.pack(fill='x')
        self._separator(sf)
        label(sf,'RECEPCIÓN',10,TEXT,True).pack(anchor='w',pady=(0,7))
        self.stats = {}
        for key, name in [('valid','Muestras válidas'),('invalid','Tramas inválidas'),('bytes','Bytes recibidos'),('age','Última muestra')]:
            row = tk.Frame(sf,bg=PANEL)
            row.pack(fill='x',pady=2)
            label(row,name,9,MUTED).pack(side='left')
            self.stats[key] = tk.StringVar(value='—')
            label(row,var=self.stats[key],size=10,bold=True).pack(side='right')
        main = tk.Frame(body,bg=BG)
        main.grid(row=0,column=1,sticky='nsew')
        cards = tk.Frame(main,bg=BG)
        cards.pack(fill='x',pady=(0,12))
        self.values = {}
        for i,(key,title,unit,color) in enumerate([('angle','ÁNGULO DE INCLINACIÓN','°',GOLD),('left','MOTOR IZQUIERDO','valor recibido',GOLD),('right','MOTOR DERECHO','valor recibido',DARK)]):
            cards.columnconfigure(i,weight=1,uniform='kpi')
            card = panel(cards)
            card.grid(row=0,column=i,sticky='nsew',padx=(0,10 if i<2 else 0))
            tk.Frame(card,bg=YELLOW if i<2 else DARK,height=3).pack(fill='x')
            inner = tk.Frame(card,bg=PANEL)
            inner.pack(fill='x',padx=13,pady=(10,11))
            label(inner,title,9,MUTED,True).pack(anchor='w')
            self.values[key] = tk.StringVar(value='—')
            label(inner,var=self.values[key],size=25,color=color,bold=True).pack(anchor='w')
            label(inner,unit,9,MUTED).pack(anchor='w')
        toolbar = panel(main)
        toolbar.pack(fill='x',pady=(0,10))
        label(toolbar,'VENTANA TEMPORAL',9,MUTED,True).pack(side='left',padx=(12,7),pady=5)
        self.window = tk.StringVar(value='15')
        combo = ttk.Combobox(toolbar,textvariable=self.window,values=('5','10','15','30','60'),state='readonly',width=5)
        combo.pack(side='left',pady=5)
        combo.bind('<<ComboboxSelected>>',lambda _: self._change_window())
        label(toolbar,'s',9,MUTED).pack(side='left',padx=(5,0))
        ttk.Button(toolbar,text='Limpiar gráficas',command=self._clear).pack(side='right',padx=(0,8),pady=5)
        self.pause_button = ttk.Button(toolbar,text='Pausar gráficas',command=self._toggle_pause)
        self.pause_button.pack(side='right',padx=7,pady=5)
        self.plots = TelemetryPlots(main)
        self.plots.pack(fill='both',expand=True)

    @staticmethod
    def _separator(parent):
        tk.Frame(parent,bg=BORDER,height=1).pack(fill='x',pady=8)

    def refresh_ports(self):
        try:
            self.connection.set_ports(available_ports())
        except Exception as exc:
            messagebox.showerror('Puertos seriales',str(exc),parent=self)

    def toggle_connection(self):
        c = self.controller
        if c.busy:
            c.disconnect()
        else:
            try:
                c.connect(self.connection.port.get(), int(self.connection.baud.get()), self.connection.mode.get()=='Simulación')
            except (ValueError,RuntimeError,OSError) as exc:
                messagebox.showerror('Conexión',str(exc),parent=self)
                return
            self.paused = False
            self.pause_button.configure(text='Pausar gráficas')
            self.dirty = True
            self.plots.update_data([],int(self.window.get()))
        self._render()

    def _render(self):
        c = self.controller
        s = c.state
        self.connection.set_controls(c.busy,c.stopping)
        status,color = {LinkStatus.CLOSED:('Desconectado',MUTED), LinkStatus.OPENING:('Conectando…',GOLD), LinkStatus.CLOSING:('Desconectando…',GOLD), LinkStatus.ERROR:('Error de enlace',RED), LinkStatus.OPEN:('Simulación' if s.demo else 'Conectado',GOLD if s.demo else GREEN)}[s.status]
        self.link_label.configure(text=status,fg=color)
        age = max(0,time.monotonic()-s.last_sample) if s.last_sample is not None else None
        if s.status == LinkStatus.ERROR:
            info = s.error
        elif s.status == LinkStatus.OPEN:
            if age is None:
                info = 'Esperando la primera trama válida.'
            elif age > 2:
                info = 'Sin telemetría reciente; últimos valores conservados.'
            else:
                info = 'Datos sintéticos de prueba.' if s.demo else 'Telemetría en recepción.'
        elif s.status == LinkStatus.CLOSED:
            info = 'Selecciona un puerto o inicia la simulación.' if s.latest is None else 'Últimos valores de la sesión cerrada.'
        else:
            info = 'Operación en curso.'
        self.info.configure(text=info)
        for key,value in [('valid',s.valid),('invalid',s.invalid),('bytes',s.rx_bytes),('age',f'{age:.1f} s' if age is not None else '—')]:
            self.stats[key].set(str(value))
        for key,var in self.values.items():
            var.set(f'{getattr(s.latest,key):.2f}' if s.latest else '—')
        self.footer.set(status+'  /  '+('Gráficas en pausa; recepción activa si hay enlace' if self.paused else 'Visualización en vivo'))

    def _toggle_pause(self):
        self.paused = not self.paused
        self.pause_button.configure(text='Reanudar gráficas' if self.paused else 'Pausar gráficas')
        self.dirty = True
        self._render()

    def _change_window(self):
        self.dirty = True

    def _clear(self):
        self.controller.history.clear()
        self.plots.update_data([],int(self.window.get()))
        self.dirty = True

    def _poll(self):
        for kind,data,stamp in self.controller.poll():
            if kind == 'rx':
                self.dirty = True
        now = time.monotonic()
        if not self.paused and self.dirty and now-self.last_draw >= .12:
            self.plots.update_data(self.controller.history,int(self.window.get()))
            self.last_draw = now
            self.dirty = False
        self._render()
        if self.closing and not self.controller.busy:
            self.destroy()
            return
        self.job = self.after(40,self._poll)

    def _close_window(self):
        self.closing = True
        self.controller.disconnect()
        if not self.controller.busy:
            if self.job is not None:
                self.after_cancel(self.job)
            self.destroy()
