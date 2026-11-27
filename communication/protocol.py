"""Conversión de bytes. No presupone límites de trama del firmware."""
ENDINGS = {'Ninguna': b'', 'LF (\\n)': b'\n', 'CR (\\r)': b'\r', 'CRLF (\\r\\n)': b'\r\n'}

def encode_command(text, mode='Texto', ending='LF (\\n)'):
    if not text:
        raise ValueError('Comando vacío.')
    if mode not in ('Texto', 'HEX'):
        raise ValueError('Formato desconocido.')
    if ending not in ENDINGS:
        raise ValueError('Terminación desconocida.')
    data = (text.encode('ascii') if mode == 'Texto' else bytes.fromhex(text)) + ENDINGS[ending]
    if not data or len(data) > 4096:
        raise ValueError('El envío debe contener entre 1 y 4096 bytes.')
    return data

def represent(data, mode='Texto'):
    """Lossless display of ASCII and nonprintable bytes, or hexadecimal."""
    if mode == 'HEX':
        return data.hex(' ').upper()
    escapes = {10: r'\n', 13: r'\r', 9: r'\t', 92: r'\\'}
    return ''.join(escapes.get(b, chr(b) if 32 <= b <= 126 else f'\\x{b:02X}') for b in data)


