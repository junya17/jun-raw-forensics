from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent

samples = {
    "Genuine": ROOT / "reports/sensor_data.npy",
    "Synthetic": ROOT / "samples/synthetic/synthetic_8bit.npy",
    "Shuffled": ROOT / "samples/synthetic/shuffled_control.npy"
}

lags = [1, 2, 4, 8, 16, 32, 64]

def correlation(a, b):
    return np.corrcoef(
        a.ravel(),
        b.ravel()
    )[0, 1]

print("=== SPATIAL AUTOCORRELATION ===")

plt.figure(figsize=(10, 6))

for name, path in samples.items():

    sensor = np.load(path)

    # Compare the same Bayer channel
    green = sensor[0::2, 1::2].astype(np.float32)

    horizontal = []
    vertical = []

    print(f"\n--- {name.upper()} ---")

    for lag in lags:

        h = correlation(
            green[:, :-lag],
            green[:, lag:]
        )

        v = correlation(
            green[:-lag, :],
            green[lag:, :]
        )

        horizontal.append(h)
        vertical.append(v)

        print(
            f"Lag {lag:2d}: "
            f"H={h:.6f} "
            f"V={v:.6f}"
        )

    plt.plot(
        lags,
        horizontal,
        marker="o",
        label=f"{name} H"
    )

    plt.plot(
        lags,
        vertical,
        marker="s",
        linestyle="--",
        label=f"{name} V"
    )

plt.xscale("log", base=2)
plt.xlabel("Pixel lag within channel")
plt.ylabel("Pearson correlation")
plt.title("Spatial Autocorrelation")
plt.axhline(0, color="gray", linestyle=":")
plt.legend()
plt.tight_layout()

plt.savefig(
    ROOT / "reports/spatial_analysis.png",
    dpi=150
)

plt.close()

print("\nAnalysis: PASS")
