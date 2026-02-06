import serial
import numpy as np
from collections import deque
import matplotlib.pyplot as plt
PORT = "COM8"   # your real port
BAUD = 115200

ser = serial.Serial(PORT, BAUD, timeout=1)

BASELINE_SAMPLES = 50
WINDOW_SIZE = 10
MOTION_THRESHOLD = 6.0   # tunable
deviations = []
baseline = []
window = deque(maxlen=WINDOW_SIZE)

print("Stay still for baseline calibration...")

while len(baseline) < BASELINE_SAMPLES:
    line = ser.readline().decode(errors='ignore').strip()
    if not line.startswith("CSI_RAW"):
        continue

    parts = line.split(",")[3:]
    iq = [complex(int(p.split(":")[0]), int(p.split(":")[1]))
          for p in parts if ":" in p]

    baseline.append(np.mean(np.abs(iq)))

baseline_mean = np.mean(baseline)
baseline_std = np.std(baseline)

print("Baseline ready")
print("Mean:", baseline_mean, "Std:", baseline_std)
print("Now start moving...")
while True:
    line = ser.readline().decode(errors='ignore').strip()
    if not line.startswith("CSI_RAW"):
        continue

    parts = line.split(",")[3:]
    iq = [complex(int(p.split(":")[0]), int(p.split(":")[1]))
          for p in parts if ":" in p]

    mean_amp = np.mean(np.abs(iq))
    window.append(mean_amp)
    filtered = np.mean(window)

    deviation = abs(filtered - baseline_mean)

    print(f"Filtered: {filtered:.2f} | Deviation: {deviation:.2f}")

    if deviation > MOTION_THRESHOLD:
        print(">>> MOTION DETECTED <<<")
    deviations.append(deviation)
    if len(deviations) > 300:
        deviations.pop(0)

plt.clf()
plt.plot(deviations)
plt.axhline(MOTION_THRESHOLD, color='r')
plt.pause(0.01)
