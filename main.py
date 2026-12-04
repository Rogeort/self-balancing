import argparse
from gui.main_window import Studio

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Monitor de telemetría del robot')
    parser.add_argument('--demo', action='store_true', help='Inicia una sesión con datos sintéticos')
    Studio(demo=parser.parse_args().demo).mainloop()
