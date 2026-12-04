# Self-balancing | Monitor de telemetría

Interfaz Python de instrumentación **solo recepción** para un robot autoequilibrado. Rediseño de la terminal COM original, conservando la separación `communication`, `core` y `gui`. No contiene firmware del robot.

## Instalación y ejecución (Windows)

Requiere Python 3.10+ con Tkinter. Desde PowerShell, en la carpeta que contiene `main.py`:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py --demo
```

Para abrir en modo normal:

```powershell
.\.venv\Scripts\python.exe main.py
```

También puede usarse `python` en lugar de `py` si corresponde. En Linux, instalar Tkinter mediante el gestor de paquetes si no está disponible. No requiere conexión a Internet durante el funcionamiento después de instalar las dependencias.

## Conexión con el robot

1. Encender y emparejar el módulo Bluetooth clásico (SPP) en el sistema operativo; la aplicación no realiza el emparejamiento.
2. Identificar el puerto COM saliente asignado al servicio SPP del módulo. Seleccionar Bluetooth / COM, actualizar la lista y elegirlo (también puede escribirse manualmente).
3. Configurar el baud rate de acuerdo con el enlace UART del módulo y el firmware; 9600 es únicamente el valor inicial heredado. 8N1, sin control de flujo.
4. Pulsar Conectar. La aplicación espera tramas espontáneas; no envía comandos, parámetros ni solicitudes. Conectado indica que se abrió el puerto, no que se ha recibido una trama válida.
5. Desconectar para cerrar el puerto. El robot debe gestionar por sí mismo el lazo de control y sus condiciones de seguridad.

## Contrato de telemetría propuesto

El ZIP original solo implementaba envío y recepción de bytes y no incluía firmware ni un contrato de tramas. Por eso se propone provisionalmente CSV ASCII con tres valores, punto decimal, orden fijo y LF al final de cada muestra (también acepta CRLF):

```text
2.35,120,-118
2.18,115,-112
1.93,108,-105
```

Representa `angulo_grados,motor_izquierdo,motor_derecho`. Los motores son valores numéricos con signo; no se atribuye una unidad física ni se escala o limita a PWM. Si el firmware transmite PWM, RPM, voltaje u otra variable, ajustar el rótulo en `gui/components/plots.py` y `gui/main_window.py`. El ángulo se supone expresado en grados; si transmite radianes, convertir en `communication/protocol.py` o modificar el rótulo. No enviar cabeceras ni otros mensajes si se desea que todas las líneas sean válidas. Las líneas vacías se ignoran; las inválidas se contabilizan. No incluye checksum, número de secuencia ni marcas de tiempo del robot. Si el firmware utiliza otro protocolo, modificar `parse_line()` y, si cambia el delimitador, `TelemetryDecoder.feed()`; actualizar pruebas y simulación.

El eje temporal representa tiempo monotónico transcurrido en el PC desde la apertura del enlace, no el instante de adquisición en el MCU. Varias tramas recibidas en una misma lectura pueden compartir tiempo. El baud rate debe permitir la tasa de telemetría: para UART 8N1, aproximadamente 10 bits por byte. Por ejemplo, 25 bytes por trama a 20 Hz implican 5000 bit/s, sin margen adicional.

## Visualización

- Gráfica superior: inclinación en grados, con línea de referencia cero.
- Gráfica inferior: señales de motor izquierdo (amarillo continuo) y derecho (gris discontinuo), con una escala común.
- Indicadores numéricos: última muestra válida. Estado del enlace y contadores por sesión. Si pasan más de 2 s sin muestras válidas, se advierte que la información no es reciente.
- Ventana temporal de 5, 10, 15, 30 o 60 s, limitada también por la memoria de las últimas 12000 muestras.
- Pausar gráficas congela el trazado, no la recepción ni los indicadores numéricos. Limpiar gráficas elimina el historial visible, no los contadores ni la última muestra.
- Al reconectar se inicia una sesión nueva y se reinician las métricas.
- Simulación: señales sintéticas de 20 Hz aproximadamente, generadas localmente y pasadas por el mismo decodificador; no son datos medidos del robot.

## Arquitectura

```text
main.py
communication/
    ports.py          Enumeración de COM
    serial_worker.py  Hilo propietario de puerto, exclusivamente lectura
    protocol.py       Decodificación incremental de tramas
    demo.py           Fuente sintética
core/
    controller.py     Cola de eventos, historial y sesión
    state.py          Estado y contadores
gui/
    main_window.py    Composición del panel y callbacks
    theme.py          Paleta y estilos
    components/
        connection.py Controles de conexión
        plots.py      Gráficas Matplotlib
tests/
    test_communication.py
    test_gui.py
```

El hilo serial no accede a Tkinter. La ventana consume la cola de eventos cada 40 ms y solicita una actualización gráfica como máximo aproximadamente cada 120 ms. El ritmo de renderizado no es el ritmo de adquisición. La cola de eventos y el historial tienen tamaño acotado; si la fuente excede sostenidamente la capacidad de procesamiento, el búfer del sistema operativo podría perder bytes. No se garantiza operación en tiempo real duro ni se registra la telemetría en disco.

## Validación

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
```

Pruebas: fragmentación, múltiples tramas, valores inválidos y recuperación; simulación, reconexión, dependencia serial ausente; puerto simulado de solo lectura; integración Tkinter (pausa/reanudación y desconexión). La prueba gráfica requiere escritorio (en Linux puede usarse `xvfb-run -a python -m unittest discover -v`). La conexión Bluetooth física y la compatibilidad del contrato con el firmware están pendientes de validación en el robot.
