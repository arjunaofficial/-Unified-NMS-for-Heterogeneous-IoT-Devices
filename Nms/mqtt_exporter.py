import time
import paho.mqtt.client as mqtt
from prometheus_client import Gauge, start_http_server

# Create a Prometheus metric for humidity
humidity_gauge = Gauge("mqtt_humidity_sensor", "Humidity value received from MQTT")

def on_message(client, userdata, message):
    try:
        value = float(message.payload.decode())
        humidity_gauge.set(value)
        print("MQTT humidity updated:", value)
    except Exception as e:
        print("Error:", e)

# Set up MQTT client (try to use newer callback API when available)
try:
    client = mqtt.Client(callback_api_version=4)
except Exception:
    # paho version may not support this parameter; fall back
    client = mqtt.Client()
client.on_message = on_message


def connect_with_retry(host="localhost", port=1883, max_attempts=6, base_delay=2):
    """Attempt to connect with exponential backoff. Returns True on success."""
    for attempt in range(1, max_attempts + 1):
        try:
            client.connect(host, port)
            print(f"Connected to MQTT broker at {host}:{port}")
            return True
        except Exception as e:
            print(f"MQTT connect attempt {attempt}/{max_attempts} failed: {e}")
            if attempt == max_attempts:
                break
            sleep_time = base_delay * (2 ** (attempt - 1))
            print(f"Retrying in {sleep_time} seconds...")
            time.sleep(sleep_time)
    return False


# Try to connect
if not connect_with_retry():
    print("Unable to connect to MQTT broker on localhost:1883.\nPlease ensure Mosquitto (or another MQTT broker) is running and reachable.")
    raise SystemExit(1)

# Subscribe to your humidity topic
client.subscribe("iot/humidity")

# Start the Prometheus metrics server on port 8001
start_http_server(8001)

print("MQTT → Prometheus exporter running on http://localhost:8001/")

# Start network loop (blocking)
client.loop_forever()
