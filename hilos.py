import threading
import time
import random

# Variable compartida
total_descargas = 0
lock = threading.Lock()          # Protege total_descargas
lock_print = threading.Lock()    # Solo para que los prints no se mezclen

def descargar_archivo(nombre, tam_mb, velocidad_mb_s=20):
    """
    Simula descargar un archivo de tam_mb MB a velocidad_mb_s MB/s,
    mostrando progreso en %.
    """
    global total_descargas

    with lock_print:
        print(f"Iniciando descarga de {nombre} (tamaño: {tam_mb} MB)...")

    descargado = 0
    pasos = 10  # 10 actualizaciones => 10%, 20%, ... 100%
    chunk = max(1, tam_mb // pasos)

    while descargado < tam_mb:
        trozo = min(chunk, tam_mb - descargado)

        # Tiempo que tarda ese trozo (simulación)
        time.sleep(trozo / velocidad_mb_s)

        descargado += trozo
        progreso = int((descargado / tam_mb) * 100)

        with lock_print:
            print(f"Descargando {nombre} [{progreso}%]...")

    with lock_print:
        print(f"Descarga de {nombre} completada ")

    # Incremento seguro del contador
    with lock:
        total_descargas += 1


# Lista de archivos con tamaño aleatorio
archivos = []
for i in range(1, 4):  # 3 archivos como el ejemplo del profe
    nombre = f"Archivo{i}.zip"
    tam_mb = random.randint(50, 200)  # tamaño aleatorio 50-200 MB
    archivos.append((nombre, tam_mb))

hilos = []

# Crear e iniciar hilos
for nombre, tam_mb in archivos:
    hilo = threading.Thread(target=descargar_archivo, args=(nombre, tam_mb))
    hilos.append(hilo)
    hilo.start()

# Esperar a que terminen
for hilo in hilos:
    hilo.join()

print(f"\nSe descargaron {total_descargas} archivos en total.")
