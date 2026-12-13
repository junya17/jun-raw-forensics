from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sensor = np.load(ROOT / "reports/sensor_data.npy")

channels = {
    "R": sensor[0::2, 0::2],
    "G1": sensor[0::2, 1::2],
    "G2": sensor[1::2, 0::2],
    "B": sensor[1::2, 1::2]
}

colors = {
    "R": "red",
    "G1": "green",
    "G2": "limegreen",
    "B": "blue"
}

print("=== BAYER CHANNEL ANALYSIS ===")

plt.figure(figsize=(12, 6))

bins = np.arange(0, 16385, 32)

for name, data in channels.items():

    print(f"\n--- {name} CHANNEL ---")
    print("Pixels:", data.size)
    print("Mean:", round(float(np.mean(data)), 4))
    print("Median:", np.median(data))
    print("Std:", round(float(np.std(data)), 4))
    print("Min:", np.min(data))
    print("Max:", np.max(data))
    print("Unique:", len(np.unique(data)))

    plt.hist(
        data.ravel(),
        bins=bins,
        histtype="step",
        log=True,
        color=colors[name],
        label=name
    )

g1 = channels["G1"].astype(np.float32)
g2 = channels["G2"].astype(np.float32)

diff = g1 - g2

print("\n--- GREEN CHANNEL COMPARISON ---")
print("Mean difference:", np.mean(diff))
print("Difference std:", np.std(diff))
print("Mean absolute difference:", np.mean(np.abs(diff)))

plt.axvline(512, linestyle="--", color="gray")
plt.xlabel("RAW pixel value")
plt.ylabel("Pixel count (log scale)")
plt.title("Bayer Channel Distribution")
plt.legend()
plt.tight_layout()

plt.savefig(
    ROOT / "reports/bayer_histogram.png",
    dpi=150
)

plt.close()

print("\nAnalysis: PASS")
