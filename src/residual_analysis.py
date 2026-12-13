from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter

ROOT = Path(__file__).resolve().parent.parent

sensor = np.load(ROOT / "reports/sensor_data.npy")

green = sensor[0::2, 1::2].astype(np.float32)

smooth = gaussian_filter(green, sigma=2.0)

residual = green - smooth

print("=== NOISE RESIDUAL ANALYSIS ===")
print("Channel: G1")
print("Resolution:", residual.shape)
print("Mean:", np.mean(residual))
print("Std deviation:", np.std(residual))
print("Median:", np.median(residual))
print("Minimum:", np.min(residual))
print("Maximum:", np.max(residual))

np.save(
    ROOT / "reports/noise_residual.npy",
    residual
)

limit = np.percentile(np.abs(residual), 99)
limit = max(float(limit), 1e-6)

fig, axes = plt.subplots(1, 3, figsize=(15, 5))

axes[0].imshow(green, cmap="gray")
axes[0].set_title("Original")

axes[1].imshow(smooth, cmap="gray")
axes[1].set_title("Smoothed")

axes[2].imshow(
    residual,
    cmap="gray",
    vmin=-limit,
    vmax=limit
)
axes[2].set_title("Noise Residual")

for ax in axes:
    ax.axis("off")

plt.tight_layout()

plt.savefig(
    ROOT / "reports/noise_residual.png",
    dpi=150
)

plt.close()

print("Residual exported.")
print("Analysis: PASS")
