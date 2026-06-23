
#sets up a flask server, listens for data, plots, saves to csv. Vibe coded, so there's plenty I'm unsure of
from flask import Flask, request
import matplotlib.pyplot as plt
import time
import threading
from queue import Queue
import csv
from datetime import datetime

app = Flask(__name__)

data_queue = Queue()

times, temps, hums = [], [], []
start_time = time.time()

# ---- CSV SETUP ----
CSV_FILENAME = "dht22_log.csv"

csv_file = open(CSV_FILENAME, mode="a", newline="")
csv_writer = csv.writer(csv_file)

# Write header only if file is empty
if csv_file.tell() == 0:
    csv_writer.writerow([
        "timestamp_iso",
        "elapsed_seconds",
        "temperature_C",
        "humidity_percent"
    ])
    csv_file.flush()

# ------------------

@app.route("/data", methods=["POST"])
def receive_data():
    data = request.get_json(force=True)
    data_queue.put(data)
    return "OK", 200

def plotting_loop():
    plt.ion()
    fig, ax = plt.subplots(2, 1, sharex=True)

    while True:
        while not data_queue.empty():
            data = data_queue.get()

            t_elapsed = time.time() - start_time
            temp = data["temperature"]
            hum = data["humidity"]

            # ---- Store in memory for plotting ----
            times.append(t_elapsed)
            temps.append(temp)
            hums.append(hum)

            times[:] = times[-100:]
            temps[:] = temps[-100:]
            hums[:] = hums[-100:]

            # ---- Write to CSV ----
            timestamp = datetime.utcnow().isoformat() + "Z"
            csv_writer.writerow([timestamp, f"{t_elapsed:.2f}", temp, hum])
            csv_file.flush()

        ax[0].cla()
        ax[1].cla()

        ax[0].plot(times, temps, "r-")
        ax[0].set_ylabel("Temp (°C)")
        ax[0].grid(True)

        ax[1].plot(times, hums, "b-")
        ax[1].set_ylabel("Humidity (%)")
        ax[1].set_xlabel("Time (s)")
        ax[1].grid(True)

        plt.pause(0.1)

if __name__ == "__main__":
    flask_thread = threading.Thread(
        target=lambda: app.run(
            host="192.168.254.113",
            port=5000,
            debug=False,
            use_reloader=False
        )
    )
    flask_thread.daemon = True
    flask_thread.start()

    try:
        plotting_loop()
    finally:
        csv_file.close()
