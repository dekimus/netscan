import ipaddress
import subprocess
import platform
import time
import threading
import sys # Importa sys para stdout
import socket # Importa socket para resolución de nombres de host
import argparse # Importa argparse para el manejo de argumentos de línea de comandos

from concurrent.futures import ThreadPoolExecutor

def animate(stop_event):
    """
    Muestra una animación ASCII en la consola hasta que se recibe una señal de parada.
    """
    animation_frames = ['-', '\\', '|', '/']
    idx = 0
    # Almacena la longitud del último mensaje para borrarlo correctamente
    last_message_len = 0
    while not stop_event.is_set():
        message = f"Escaneando red... {animation_frames[idx % len(animation_frames)]}"
        sys.stdout.write("\r" + " " * last_message_len + "\r") # Borra la línea anterior
        sys.stdout.write(message)
        sys.stdout.flush()
        last_message_len = len(message)
        idx += 1
        time.sleep(0.1)
    sys.stdout.write("\r" + " " * last_message_len + "\r") # Borrado final
    sys.stdout.flush()


def get_hostname_from_ip(ip_address):
    """
    Intenta resolver el nombre de host de una dirección IP usando DNS inverso.
    """
    try:
        hostname, _, _ = socket.gethostbyaddr(str(ip_address))
        return hostname
    except socket.herror:
        return "No resuelto."
    except Exception as e:
        return f"Error al resolver: {e}"


def ping_ip(ip_address):
    """
    Hace ping a una dirección IP y devuelve True si está activa, False en caso contrario.
    """
    # Determina el comando ping según el sistema operativo
    param = '-n 1' if platform.system().lower() == 'windows' else '-c 1'
    
    command_str = f"ping {param} {str(ip_address)}"

    try:
        result = subprocess.run(command_str, shell=True, capture_output=True, text=True, timeout=1)

        if result.returncode == 0:
            return True
        else:
            return False
    except subprocess.TimeoutExpired:
        return False
    except Exception as e:
        print(f"Error al hacer ping a {ip_address}: {e}")
        return False

def scan_subnet(subnet_cidr, stop_event): # Parámetro stop_event añadido
    """
    Recorre una subred y devuelve una lista de direcciones IP activas con su nombre de host.
    """
    active_hosts_info = []
    try:
        # Crea un objeto de red a partir de la notación CIDR
        network = ipaddress.ip_network(subnet_cidr, strict=False)

        # Usamos ThreadPoolExecutor para ejecutar pings en paralelo
        # El número de workers puede ajustarse según la capacidad de tu máquina
        with ThreadPoolExecutor(max_workers=50) as executor:
            # Mapea la función ping_ip a cada host en la red
            # `network.hosts()` itera sobre todas las IPs utilizables en la subred (excluyendo la dirección de red y la de broadcast)
            future_to_ip = {executor.submit(ping_ip, host): host for host in network.hosts()}

            for future in future_to_ip:
                ip = future_to_ip[future]
                try:
                    is_active = future.result() # ping_ip ahora devuelve solo True/False
                    if is_active:
                        hostname = get_hostname_from_ip(ip)
                        active_hosts_info.append(f"Host Activo: {ip} (Nombre: {hostname})")
                except Exception as exc:
                    print(f"'{ip}' generó una excepción: {exc}")

    except ValueError:
        print(f"Error: La subred '{subnet_cidr}' no es válida. Usa el formato CIDR (ej. 192.168.1.0/24).")
    except Exception as e:
        print(f"Ocurrió un error inesperado: {e}")
    finally:
        stop_event.set() # Señaliza a la animación para que se detenga

    return active_hosts_info

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Escáner de red simple para encontrar hosts activos y sus nombres de host.")
    parser.add_argument("subnet", nargs="?", help="La subred a escanear (ej. 192.168.1.0/24). Si no se proporciona, se pedirá interactivamente.")
    parser.add_argument("-S", "--save-to", metavar="NOMBRE_ARCHIVO", help="Guarda la salida del escaneo en el archivo especificado.")

    args = parser.parse_args()

    subnet_to_scan = args.subnet
    if not subnet_to_scan:
        subnet_to_scan = input("Introduce la subred a escanear (ej. 192.168.1.0/24): ")
        if subnet_to_scan == "":
            print("No se ha facilitado subred, escaneando la subred por defecto 192.168.1.0/24")
            subnet_to_scan = "192.168.1.0/24"

    if subnet_to_scan:
        print(f"Escaneando la subred: {subnet_to_scan}")
        stop_animation_event = threading.Event()
        animation_thread = threading.Thread(target=animate, args=(stop_animation_event,))
        animation_thread.daemon = True # Permite que el programa principal se cierre incluso si el hilo sigue ejecutándose
        animation_thread.start()

        found_active_hosts = scan_subnet(subnet_to_scan, stop_animation_event) # Pasa el evento

        animation_thread.join() # Espera a que el hilo de la animación termine

        output_lines = ["--- Resumen de Hosts Activos ---"]
        if found_active_hosts:
            print(output_lines)
            for host_info in found_active_hosts:
                output_lines.append(host_info)
                print(host_info)
            print("-----------------------------------")
            print("Escaneo completado.")
            output_lines.append("-----------------------------------")
            output_lines.append("Escaneo completado.")
        else:
            output_lines.append("No se encontraron hosts activos en la subred especificada.")

        if args.save_to:
            try:
                with open(args.save_to, 'w') as f:
                    for line in output_lines:
                        f.write(line + "\n")
                print(f"\nSalida guardada en '{args.save_to}'")
            except IOError as e:
                print(f"\nError al guardar la salida en el archivo '{args.save_to}': {e}")
        else:
            for line in output_lines:
                print(line)