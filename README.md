# Monitor de Salud de Servicios y Alertas

Herramienta en Python para monitorear disponibilidad, códigos HTTP y tiempos de respuesta de servicios web o APIs, registrando hallazgos y generando reportes automáticos de *uptime*.

## Características
- Verificación de estado HTTP y medición de latencia en milisegundos.
- Detección de fallos de red/timeout con registro de alertas en `logs_salud.csv`.
- Generación automática de reporte consolidado en `reporte_uptime.md`.
- Incluye `run_linux.sh` para ejecución automatizada en Linux (por ejemplo con `cron`).

## Tecnologías
- Python 3 / `requests`
- CSV / JSON / Markdown
- Bash (Linux)

## Instalación y ejecución
```bash
git clone [https://github.com/CrisPerezNavarro/monitor-salud-servicios.git](https://github.com/CrisPerezNavarro/monitor-salud-servicios.git)
cd monitor-salud-servicios
python -m venv venv
# En Windows: venv\Scripts\activate
# En Linux/Mac: source venv/bin/activate
pip install -r requirements.txt
python monitor.py