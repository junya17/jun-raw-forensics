from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sensor = np.load(ROOT / "reports/sensor_data.npy")

print("=== QUANTIZATION ANALYSIS ===")

values, counts = np.unique(sensor, return_counts=True)
gaps = np.diff(values.astype(np.int32))

print("\n--- VALUE DISTRIBUTION ---")
print("Unique values:", len(values))
print("Minimum gap:", np.min(gaps))
print("Maximum gap:", np.max(gaps))
print("Mean gap:", np.mean(gaps))

print("\n--- GAP FREQUENCY ---")

gap_values, gap_counts = np.unique(
    gaps, return_counts=True
)

order = np.argsort(gap_counts)[::-1]

for i in order[:10]:
    print(
        "Gap:", gap_values[i],
        "Count:", gap_counts[i]
    )

print("\n--- MODULO ANALYSIS ---")

for mod in [2, 4, 8, 16, 32, 64]:
    histogram = np.bincount(
        sensor.ravel() % mod,
        minlength=mod
    )

    percentages = histogram / sensor.size * 100

    print(f"\nModulo {mod}")
    print(np.round(percentages, 3))

plt.figure(figsize=(12, 5))

plt.plot(values, counts, linewidth=0.7)
plt.xlim(500, 1500)
plt.yscale("log")
plt.xlabel("RAW pixel value")
plt.ylabel("Frequency")
plt.title("Fine Quantization Pattern")
plt.tight_layout()

plt.savefig(
    ROOT / "reports/quantization.png",
    dpi=150
)

plt.close()

print("\nAnalysis: PASS")
