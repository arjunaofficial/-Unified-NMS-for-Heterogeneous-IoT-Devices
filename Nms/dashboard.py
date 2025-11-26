import random
import time
import os
import urllib.request
import re

SENSOR_URL = os.environ.get("SENSOR_URL", "http://127.0.0.1:5002")
DASH_ITERATIONS = int(os.environ.get("DASH_ITERATIONS", "0"))  # 0 = infinite loop


def get_rest_temperature(timeout=2.0):
    """Try to read the temperature from /metrics (preferred), fallback to /.

    Returns float temperature or None on failure.
    """
    # try /metrics first
    try:
        url = SENSOR_URL.rstrip("/") + "/metrics"
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            text = resp.read().decode("utf-8", errors="ignore")
        m = re.search(r"^temperature_sensor\s+([0-9.+\-eE]+)$", text, re.M)
        if m:
            return float(m.group(1))
    except Exception:
        pass

    # fallback to root which may return plain text like: 'temperature_sensor 25.0'
    try:
        url = SENSOR_URL.rstrip("/") + "/"
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            text = resp.read().decode("utf-8", errors="ignore").strip()
        parts = text.split()
        if len(parts) >= 2 and parts[0].lower().startswith("temperature"):
            try:
                return float(parts[1])
            except Exception:
                return None
    except Exception:
        pass

    return None

def get_mqtt_humidity():
    return random.randint(40, 80)  # replace with real MQTT later

def get_snmp_cpu():
    return random.randint(10, 90)

def _display_once():
    print("\n===== Unified Network Dashboard =====")
    temp = get_rest_temperature()
    temp_display = f"{temp} °C" if temp is not None else "(unavailable)"
    print("REST Temperature Sensor   :", temp_display)
    print("MQTT Humidity Sensor      :", get_mqtt_humidity(), "%")
    print("SNMP CPU Load Sensor      :", get_snmp_cpu(), "%")
    print("====================================")


if DASH_ITERATIONS > 0:
    for _ in range(DASH_ITERATIONS):
        _display_once()
        time.sleep(2)
else:
    while True:
        _display_once()
        time.sleep(2)
