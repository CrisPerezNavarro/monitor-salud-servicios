import csv
import json
import os
import time
from datetime import datetime
import requests

CONFIG_FILE = "urls.json"
LOG_FILE = "logs_salud.csv"
REPORT_FILE = "reporte_uptime.md"
TIMEOUT_SECONDS = 5


def cargar_servicios():
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def revisar_servicio(servicio):
    inicio = time.perf_counter()
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        resp = requests.get(servicio["url"], timeout=TIMEOUT_SECONDS)
        latencia_ms = round((time.perf_counter() - inicio) * 1000, 2)
        estado = "OK" if 200 <= resp.status_code < 400 else "ALERTA"
        return {
            "fecha": fecha,
            "nombre": servicio["nombre"],
            "url": servicio["url"],
            "codigo_http": resp.status_code,
            "latencia_ms": latencia_ms,
            "estado": estado,
            "detalle": "Respuesta normal" if estado == "OK" else f"Código HTTP {resp.status_code}",
        }
    except requests.RequestException as e:
        latencia_ms = round((time.perf_counter() - inicio) * 1000, 2)
        return {
            "fecha": fecha,
            "nombre": servicio["nombre"],
            "url": servicio["url"],
            "codigo_http": "ERR",
            "latencia_ms": latencia_ms,
            "estado": "ALERTA",
            "detalle": str(e),
        }


def guardar_log(resultados):
    existe = os.path.exists(LOG_FILE)
    campos = ["fecha", "nombre", "url", "codigo_http", "latencia_ms", "estado", "detalle"]
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=campos)
        if not existe:
            writer.writeheader()
        writer.writerows(resultados)


def generar_reporte():
    resumen = {}
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            nombre = row["nombre"]
            if nombre not in resumen:
                resumen[nombre] = {"total": 0, "ok": 0, "latencias": []}
            resumen[nombre]["total"] += 1
            if row["estado"] == "OK":
                resumen[nombre]["ok"] += 1
            resumen[nombre]["latencias"].append(float(row["latencia_ms"]))

    lineas = [
        "# Reporte de Disponibilidad (Uptime)",
        f"_Última actualización: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}_\n",
        "| Servicio | Revisiones | Uptime (%) | Latencia promedio (ms) |",
        "| :--- | :---: | :---: | :---: |",
    ]
    for nombre, stats in resumen.items():
        uptime = round((stats["ok"] / stats["total"]) * 100, 1)
        prom = round(sum(stats["latencias"]) / len(stats["latencias"]), 2)
        lineas.append(f"| {nombre} | {stats['total']} | {uptime}% | {prom} ms |")

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas))


def main():
    servicios = cargar_servicios()
    resultados = []
    print("=== Ejecutando chequeo de salud ===")
    for s in servicios:
        res = revisar_servicio(s)
        resultados.append(res)
        print(f"[{res['estado']}] {res['nombre']} -> HTTP {res['codigo_http']} ({res['latencia_ms']} ms)")
    guardar_log(resultados)
    generar_reporte()
    print(f"Hallazgos guardados en {LOG_FILE} y resumen en {REPORT_FILE}")


if __name__ == "__main__":
    main()