from flask import Flask, jsonify, Response, request
import os
import time
import math
import random
import threading
from prometheus_client import Gauge, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)
temperature = Gauge("temperature_sensor", "Temperature Reading")

# --- Simulator configuration (can be controlled with environment variables) ---
# Modes: constant, sin, random, walk, sequence
SIM_MODE = os.environ.get("SIM_MODE", "sin")
SIM_BASE = float(os.environ.get("SIM_BASE", "25.0"))
SIM_AMP = float(os.environ.get("SIM_AMP", "2.0"))
SIM_PERIOD = float(os.environ.get("SIM_PERIOD", "60"))  # seconds for a full sine wave
SIM_MIN = float(os.environ.get("SIM_MIN", "15.0"))
SIM_MAX = float(os.environ.get("SIM_MAX", "35.0"))
SIM_STEP = float(os.environ.get("SIM_STEP", "0.5"))  # step size for walk
SIM_SEQ = os.environ.get("SIM_SEQUENCE", "25,26,27,26")
SIM_INTERVAL = float(os.environ.get("SIM_INTERVAL", "2.0"))  # update interval (seconds)

# parsed sequence
try:
    SIM_SEQUENCE = [float(x) for x in SIM_SEQ.split(",") if x.strip() != ""]
except Exception:
    SIM_SEQUENCE = [SIM_BASE]

# simulator state
sim_state = {
    "mode": SIM_MODE,
    "value": SIM_BASE,
    "start": time.time(),
    "seq_index": 0,
}

sim_lock = threading.Lock()

def simulator_step():
    """Compute a new simulated temperature value based on the selected mode."""
    mode = sim_state["mode"]
    now = time.time()
    if mode == "constant":
        return SIM_BASE
    if mode == "sin":
        # sine wave around base
        phase = 2 * math.pi * ((now - sim_state["start"]) / SIM_PERIOD)
        return SIM_BASE + SIM_AMP * math.sin(phase)
    if mode == "random":
        return random.uniform(SIM_MIN, SIM_MAX)
    if mode == "walk":
        # random walk bounded by min/max
        cur = sim_state.get("value", SIM_BASE)
        delta = random.uniform(-SIM_STEP, SIM_STEP)
        nxt = cur + delta
        return max(SIM_MIN, min(SIM_MAX, nxt))
    if mode == "sequence":
        idx = sim_state.get("seq_index", 0)
        val = SIM_SEQUENCE[idx % len(SIM_SEQUENCE)]
        sim_state["seq_index"] = (idx + 1) % len(SIM_SEQUENCE)
        return val
    # fallback
    return SIM_BASE

def simulator_loop():
    while True:
        try:
            with sim_lock:
                new_val = simulator_step()
                sim_state["value"] = new_val
        except Exception:
            pass
        time.sleep(SIM_INTERVAL)

# start background simulator thread
sim_thread = threading.Thread(target=simulator_loop, daemon=True)
sim_thread.start()

@app.route("/metrics")
def metrics():
    # set the gauge and print a simple metric line for quick inspection
    with sim_lock:
        value = sim_state.get("value", SIM_BASE)
    temperature.set(value)
    try:
        print(f"temperature_sensor {value}")
    except Exception:
        pass
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


@app.route("/")
def index():
    # Return the simple metric line on the root path for quick checks
    with sim_lock:
        value = sim_state.get("value", SIM_BASE)
    return Response(f"temperature_sensor {value}\n", mimetype="text/plain"), 200


@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    # print the initial temperature on startup
    try:
        with sim_lock:
            value = sim_state.get("value", SIM_BASE)
        print(f"temperature_sensor {value}")
    except Exception:
        pass
    app.run(port=port)
