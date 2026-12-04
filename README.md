# Self-balancing | Monitor de telemetría

Interfaz gráfica en Python para visualizar el ángulo de inclinación y las señales de los motores de un robot autoequilibrado mediante comunicación Bluetooth serial (SPP). La aplicación recibe datos; el control del robot se ejecuta en el microcontrolador.

## Requisitos e instalación

- Python 3.10 o superior con Tkinter.
- Matplotlib y PySerial.
- Módulo Bluetooth clásico con puerto serial virtual.

Desde el directorio del proyecto:

```bash
python -m pip install -r requirements.txt
python main.py
```

Para ejecutar la interfaz con datos simulados:

```bash
python main.py --demo
```

## Conexión

1. Emparejar el módulo Bluetooth desde el sistema operativo.
2. Seleccionar el puerto COM asignado y la velocidad de transmisión (9600 bps por defecto, configuración 8N1).
3. Pulsar **Conectar** para iniciar la recepción o **Desconectar** para cerrar el puerto.

## Telemetría

La aplicación admite tramas CSV ASCII delimitadas por LF o CRLF, con tres campos numéricos separados por comas y punto decimal:

```text
angulo,motor_izquierdo,motor_derecho
```

Ejemplo de trama:

```text
2.35,120,-118
```

El ángulo se expresa en grados. Las señales de los motores se muestran en las unidades transmitidas por el firmware, sin conversión. No se transmiten cabeceras. El tiempo de las gráficas corresponde a la recepción en la computadora.

El formato debe coincidir con el firmware; su decodificación se define en `communication/protocol.py`.

## Funciones

- Visualización del ángulo y de las señales de ambos motores en gráficas independientes.
- Indicadores numéricos, estado de conexión y contadores de recepción.
- Selección de ventana temporal, pausa y limpieza de gráficas.
- Recepción serial en un hilo independiente y procesamiento de eventos mediante una cola.
- Simulación local de telemetría.

## Estructura

| Archivo o módulo | Función |
| --- | --- |
| `main.py` | Inicio de la aplicación. |
| `communication/ports.py` | Enumeración de puertos seriales. |
| `communication/serial_worker.py` | Recepción serial. |
| `communication/protocol.py` | Decodificación y validación de tramas. |
| `communication/demo.py` | Generación de datos simulados. |
| `core/controller.py` | Gestión de sesiones, eventos e historial. |
| `core/state.py` | Estado de conexión y métricas. |
| `gui/main_window.py` | Ventana principal. |
| `gui/theme.py` | Estilos gráficos. |
| `gui/components/connection.py` | Controles de conexión. |
| `gui/components/plots.py` | Gráficas temporales. |
| `tests/` | Pruebas de comunicación e interfaz. |

## Pruebas

```bash
python -m unittest discover -v
```

Las pruebas utilizan datos sintéticos y un puerto serial simulado. La conexión física y la compatibilidad con el firmware requieren validación en el robot.
