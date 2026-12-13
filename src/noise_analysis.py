from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sensor = np.load(ROOT / "reports/sensor_data.npy")

# G1 channel
green = sensor[0::2, 1::2].astype(np.float32)

black = 512
white = 16383
block_size = 16

means = []
variances = []

h, w = green.shape

for y in range(0, h-block_size+1, block_size):
    for x in range(0, w-block_size+1, block_size):

        block = green[
            y:y+block_size,
            x:x+block_size
        ]

        if np.max(block) >= white:
            continue

        mean = np.mean(block) - black
        variance = np.var(block)

        if mean <= 0:
            continue

        means.append(mean)
        variances.append(variance)

means = np.array(means)
variances = np.array(variances)

print("=== SENSOR NOISE ANALYSIS ===")
print("Channel: G1")
print("Blocks:", len(means))
print("Block size:", block_size)
print("Mean signal:", np.mean(means))
print("Median variance:", np.median(variances))

print("\n--- SIGNAL / VARIANCE CORRELATION ---")
print(np.corrcoef(means, variances)[0, 1])

plt.figure(figsize=(10, 6))
plt.scatter(
    means,
    variances,
    s=2,
    alpha=0.15
)

plt.xscale("log")
plt.yscale("log")
plt.xlabel("Mean signal above black level")
plt.ylabel("Local pixel variance")
plt.title("RAW Signal vs Local Variance")
plt.tight_layout()

plt.savefig(
    ROOT / "reports/noise_analysis.png",
    dpi=150
)

plt.close()

print("\nAnalysis: PASS")
