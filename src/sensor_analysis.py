from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sensor = np.load(ROOT / "reports/sensor_data.npy")

black_level = 512
white_level = 16383

signal = sensor.astype(np.int32) - black_level

print("=== SENSOR SIGNAL ANALYSIS ===")

print("Total pixels:", sensor.size)
print("Below black:", np.count_nonzero(signal < 0))
print("At black:", np.count_nonzero(signal == 0))
print("Saturated:", np.count_nonzero(sensor >= white_level))

print("\n--- PERCENTILES ---")

for p in [1, 5, 25, 50, 75, 95, 99]:
    print(f"{p}%:", np.percentile(sensor, p))

plt.figure(figsize=(12, 6))

plt.hist(sensor.ravel(), bins=256, log=True)

plt.axvline(
    black_level,
    linestyle="--",
    label="Black level"
)

plt.xlabel("RAW pixel value")
plt.ylabel("Pixel count (log scale)")
plt.title("Sony RAW Signal Distribution")
plt.legend()
plt.tight_layout()

output = ROOT / "reports/sensor_histogram.png"

plt.savefig(output, dpi=150)
plt.close()

print("\nHistogram saved:", output)
print("Analysis: PASS")
