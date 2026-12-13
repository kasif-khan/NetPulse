import csv
import subprocess
import socket
import time
from datetime import datetime

def ping(ip):
    result = subprocess.run(
        ["ping", "-n", "1", "-w", "1000", ip],
        capture_output=True,
        text=True
    )
    return "TTL=" in result.stdout

def check_port(ip, port):
    s = socket.socket()
    s.settimeout(1)
    start = time.time()
    try:
        s.connect((ip, port))
        ms = round ((time.time() - start) * 1000)
        return "OPEN" + str(ms) + "ms"
    except OSError:
        return "CLOSED"
    finally:
        s.close()

print("NetPulse report")
print("-" * 40)

results = []

with open("devices.csv") as f:
    for row in csv.DictReader(f):
        if ping(row["ip"]):
            status = "UP"
        else:
            status = "DOWN"
        port = int(row["port"])
        result = check_port(row["ip"], port)
        print(row["name"], row["ip"], status, port, result)
        results.append((row["name"], row["ip"], status, port, result))

stamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
filename = "report_" + stamp + ".csv"
with open(filename, "w", newline="") as out:
    writer = csv.writer(out)
    writer.writerow(["name", "ip", "ping", "port", "port_status"])
    writer.writerows(results)
print("Saved", filename)