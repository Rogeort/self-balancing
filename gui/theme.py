import tkinter as tk
from tkinter import ttk

BG = '#101722'
PANEL = '#182333'
FIELD = '#101a29'
BORDER = '#2b3b50'
TEXT = '#e2eaf4'
MUTED = '#9bacc1'
BLUE = '#3578dc'
CYAN = '#5dd6ed'
GREEN = '#62d6a2'
RED = '#f38b8b'
AMBER = '#f1c479'
FONT = 'Segoe UI'
MONO = 'Consolas'


def apply_theme(root):
    style = ttk.Style(root)
    style.theme_use('clam')
    style.configure('.', font=(FONT, 10), background=PANEL, foreground=TEXT)
    style.configure('TFrame', background=PANEL)
    style.configure('TLabel', background=PANEL, foreground=TEXT)
    style.configure('TButton', padding=(10, 7), background=BORDER, foreground=TEXT, borderwidth=0)
    style.map('TButton', background=[('active', '#3b506b'), ('disabled', '#202c3c')], foreground=[('disabled', '#728297')])
    style.configure('Accent.TButton', background=BLUE, foreground='white', font=(FONT, 10, 'bold'))
    style.map('Accent.TButton', background=[('active', '#4588ed'), ('disabled', '#263b57')])
    style.configure('TCombobox', fieldbackground=FIELD, background=BORDER, foreground=TEXT,
                    arrowcolor=TEXT, bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER, padding=5)
    style.map('TCombobox', fieldbackground=[('readonly', FIELD), ('disabled', PANEL)],
              foreground=[('disabled', MUTED), ('readonly', TEXT)], selectbackground=[('readonly', FIELD)],
              selectforeground=[('readonly', TEXT)])
    style.configure('TEntry', fieldbackground=FIELD, foreground=TEXT, insertcolor=TEXT,
                    bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER, padding=7)
    style.map('TEntry', fieldbackground=[('disabled', PANEL)], foreground=[('disabled', MUTED)])
    style.configure('TCheckbutton', background=PANEL, foreground=MUTED)
    style.map('TCheckbutton', background=[('active', PANEL)])
    style.configure('Vertical.TScrollbar', background=BORDER, troughcolor=FIELD, arrowcolor=MUTED, bordercolor=PANEL)
    root.option_add('*TCombobox*Listbox.background', FIELD)
    root.option_add('*TCombobox*Listbox.foreground', TEXT)
    root.option_add('*TCombobox*Listbox.selectBackground', BLUE)
    root.option_add('*TCombobox*Listbox.selectForeground', 'white')

def label(parent, text='', size=10, color=TEXT, bold=False, var=None, bg=PANEL):
    return tk.Label(parent, text=text, textvariable=var, font=(FONT, size, 'bold' if bold else 'normal'),
                    bg=bg, fg=color, anchor='w')

def panel(parent):
    return tk.Frame(parent, bg=PANEL, highlightbackground=BORDER, highlightthickness=1, bd=0)
