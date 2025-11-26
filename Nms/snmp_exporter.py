from flask import Flask, Response
from prometheus_client import Gauge, generate_latest, CONTENT_TYPE_LATEST
import random
import time
import threading

app = Flask(__name__)

cpu_load = Gauge("cpu_load", "Simulated SNMP CPU Load")

current_value = 50  # starting value


def update_cpu_load():
    global current_value
    while True:
        # random CPU load between 10–90
        current_value = random.randint(10, 90)
        cpu_load.set(current_value)
        time.sleep(3)


@app.route("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


@app.route("/")
def index():
    return f"cpu_load {current_value}\n", 200


if __name__ == "__main__":
    # background thread to update simulated CPU
    t = threading.Thread(target=update_cpu_load, daemon=True)
    t.start()

    print("SNMP Exporter running on http://localhost:8002/")
    app.run(host="0.0.0.0", port=8002)
