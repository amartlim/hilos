import threading
import time
import random

# Locks
lock = threading.Lock()          # Protege total_descargas
lock_print = threading.Lock()    # Evita que los prints se mezclen

# Variable compartida
total_descargas = 0

def trabajo_pesado(iteraciones: int):
    """Simula CPU: cálculo pesado como en el ejemplo del profe."""
    total = 0
    for _ in range(iteraciones):
        total += 1
    return total

def descargar_archivo(nombre, tam_mb, velocidad_mb_s=20, modo="io", factor_cpu=200_000):
    """
    modo="io"  -> usa time.sleep (I/O)  -> con hilos VA MÁS RÁPIDO
    modo="cpu" -> usa trabajo_pesado    -> con hilos NO mejora por el GIL
    """
    global total_descargas

    with lock_print:
        print(f"Iniciando {modo.upper()} de {nombre} (tamaño: {tam_mb} MB)...")

    descargado = 0
    pasos = 10
    chunk = max(1, tam_mb // pasos)

    while descargado < tam_mb:
        trozo = min(chunk, tam_mb - descargado)

        if modo == "io":
            # Simula espera (I/O): aquí los hilos ayudan
            time.sleep(trozo / velocidad_mb_s)
        else:
            # Simula cálculo (CPU): aquí el GIL hace que los hilos NO aceleren
            trabajo_pesado(trozo * factor_cpu)

        descargado += trozo
        progreso = int((descargado / tam_mb) * 100)

        with lock_print:
            print(f"{modo.upper()} {nombre} [{progreso}%]...")

    with lock_print:
        print(f"✅ {modo.upper()} de {nombre} completada.")

    with lock:
        total_descargas += 1


def ejecutar(archivos, modo="io", con_hilos=True):
    """Ejecuta descargas en modo secuencial o con hilos y mide el tiempo."""
    global total_descargas
    total_descargas = 0

    t0 = time.perf_counter()

    if con_hilos:
        hilos = []
        for nombre, tam_mb in archivos:
            hilo = threading.Thread(target=descargar_archivo, args=(nombre, tam_mb), kwargs={"modo": modo})
            hilos.append(hilo)
            hilo.start()
        for hilo in hilos:
            hilo.join()
    else:
        for nombre, tam_mb in archivos:
            descargar_archivo(nombre, tam_mb, modo=modo)

    t1 = time.perf_counter()
    tipo = "HILOS" if con_hilos else "SECUENCIAL"
    print(f"\n➡️  {modo.upper()} - {tipo}: {t1 - t0:.2f} s | total_descargas = {total_descargas}\n")


# --------- MISMA LISTA para comparar (importante) ----------
archivos = []
for i in range(1, 4):
    nombre = f"Archivo{i}.zip"
    tam_mb = random.randint(50, 200)
    archivos.append((nombre, tam_mb))

print("ARCHIVOS:", archivos, "\n")

# 1) IO: hilos vs secuencial (aquí hilos suele ganar)
ejecutar(archivos, modo="io", con_hilos=False)
ejecutar(archivos, modo="io", con_hilos=True)

# 2) CPU: hilos vs secuencial (aquí verás el GIL: casi igual)
ejecutar(archivos, modo="cpu", con_hilos=False)
ejecutar(archivos, modo="cpu", con_hilos=True)
