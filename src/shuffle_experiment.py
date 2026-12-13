from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent

sensor = np.load(ROOT / "reports/sensor_data.npy")

rng = np.random.default_rng(42)

shuffled = sensor.copy()

# Shuffle independently within each Bayer channel
for y in range(2):
    for x in range(2):

        channel = shuffled[y::2, x::2]
        values = channel.flatten()

        rng.shuffle(values)

        channel[:] = values.reshape(channel.shape)

output = ROOT / "samples/synthetic/shuffled_control.npy"

np.save(output, shuffled)

original_counts = np.bincount(sensor.ravel())
shuffled_counts = np.bincount(shuffled.ravel())

print("=== SHUFFLE EXPERIMENT ===")
print("Source: Shuffled genuine sensor data")
print("Resolution:", shuffled.shape)
print("Original mean:", np.mean(sensor))
print("Shuffled mean:", np.mean(shuffled))
print("Original std:", np.std(sensor))
print("Shuffled std:", np.std(shuffled))
print("Histogram match:",
      np.array_equal(original_counts, shuffled_counts))
print("Saved:", output)
print("Generation: PASS")
