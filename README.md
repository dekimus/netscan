# NetScan - Escáner de Red

Una herramienta de línea de comandos simple y eficiente para escanear una subred, descubrir hosts activos mediante ping y resolver sus nombres de host.

## Características

- **Escaneo de Subred:** Escanea una red completa especificada en notación CIDR (ej. `192.168.1.0/24`).
- **Detección de Hosts Activos:** Utiliza `ping` para identificar qué hosts están activos en la red.
- **Resolución de Nombres:** Intenta resolver el nombre de host (hostname) para cada dirección IP activa.
- **Ejecución Paralela:** Emplea un pool de hilos (`ThreadPoolExecutor`) para realizar los pings de forma concurrente, acelerando significativamente el escaneo.
- **Guardar Resultados:** Permite guardar la lista de hosts activos en un archivo de texto.
- **Animación de Estado:** Muestra una animación en la consola mientras el escaneo está en progreso.

## Requisitos

- Python 3

## Uso

1.  Clona o descarga el script `netscan.py`.
2.  Abre una terminal en el directorio donde se encuentra el script.

**Escanear una subred específica:**

```bash
python netscan.py 192.168.1.0/24
```

**Escanear y guardar la salida en un archivo:**

```bash
python netscan.py 192.168.1.0/24 -S resultados.txt
```

Si no se proporciona una subred, el script la solicitará de forma interactiva.
