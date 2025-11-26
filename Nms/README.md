# Unified NMS for Heterogeneous IoT Devices

Small project that includes lightweight exporters and simulators for testing a unified network management stack.

Contents
- `rest_sensor.py` — simple Flask app that exposes a simulated temperature sensor on `/` and Prometheus metrics on `/metrics`.
- `mqtt_exporter.py` — MQTT → Prometheus exporter that listens on topic `iot/humidity` and exposes metrics at port `8001`.
- `dashboard.py` — simple console dashboard that reads the REST sensor and prints aggregated values.

Quick start

1. Install requirements (recommended in a virtualenv):
```
python -m pip install -r requirements.txt
```

2. Run the REST temperature simulator (default port 5002):
```
python rest_sensor.py
```

3. Run the MQTT exporter (foreground, prints humidity when it changes):
```
python mqtt_exporter.py
```

4. Run the dashboard (reads REST sensor):
```
$env:DASH_ITERATIONS='3'; python dashboard.py
```

Environment variables (examples)
- `SIM_MODE` — simulator mode: `constant|sin|random|walk|sequence` (default `walk`).
- `SIM_BASE`, `SIM_AMP`, `SIM_INTERVAL` — simulator parameters.
- `SENSOR_URL` — dashboard REST sensor URL (default `http://127.0.0.1:5002`).
- `PRINT_ON_CHANGE` — exporter prints only on value change (default `true`).
- `AUTO_EXIT_ENABLED` — set to `true` to enable auto-exit behavior.

Prometheus
- REST sensor metrics: `http://127.0.0.1:5002/metrics` (metric name `temperature_sensor`).
- MQTT exporter metrics: `http://127.0.0.1:8001/metrics` (metric name `mqtt_humidity_sensor`).

Push to GitHub
- Create a repository on GitHub and push from your local machine (see commands below).

License
- MIT (change as needed)

---
If you'd like, I can also add a `requirements.txt`, a small `docker-compose.yml` to run mosquitto + services, or help you push this repository to GitHub from your machine.
