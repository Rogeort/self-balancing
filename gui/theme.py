import tkinter as tk
from tkinter import ttk

BG = '#F5F5F1'
PANEL = '#FFFFFF'
BORDER = '#E5E4DC'
TEXT = '#262821'
MUTED = '#72746C'
YELLOW = '#F6CF36'
GOLD = '#A57900'
GRAPH = '#D8A500'
DARK = '#535A61'
GREEN = '#267447'
RED = '#A23F34'
FONT = 'Segoe UI'


def apply_theme(root):
    s = ttk.Style(root)
    s.theme_use('clam')
    s.configure('.', font=(FONT, 10), background=PANEL, foreground=TEXT)
    s.configure('TButton', padding=(9,7), background='#F0EFE9', bordercolor=BORDER, relief='flat')
    s.map('TButton', background=[('disabled', '#F2F2EF'), ('active', '#E6E4DB')], foreground=[('disabled', '#A4A49C')])
    s.configure('Accent.TButton', background=YELLOW, font=(FONT, 10, 'bold'), padding=(10,10))
    s.map('Accent.TButton', background=[('disabled', '#ECE9D9'), ('active', '#E8B924')])
    s.configure('TCombobox', fieldbackground=PANEL, background='#F4F3EE', bordercolor=BORDER,
                lightcolor=BORDER, darkcolor=BORDER, padding=5, arrowcolor=TEXT)
    s.map('TCombobox', fieldbackground=[('readonly', PANEL), ('disabled', BG)],
          selectbackground=[('readonly', PANEL)], selectforeground=[('readonly', TEXT)])
    root.option_add('*TCombobox*Listbox.selectBackground', YELLOW)
    root.option_add('*TCombobox*Listbox.selectForeground', TEXT)


def label(parent, text='', size=10, color=TEXT, bold=False, var=None, bg=PANEL):
    return tk.Label(parent, text=text, textvariable=var, font=(FONT, size, 'bold' if bold else 'normal'),
                    bg=bg, fg=color, anchor='w')


def panel(parent):
    return tk.Frame(parent, bg=PANEL, highlightbackground=BORDER, highlightthickness=1, bd=0)
