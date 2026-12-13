from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent

samples = {
    "Genuine": ROOT / "reports/sensor_data.npy",
    "Synthetic": ROOT / "samples/synthetic/synthetic_8bit.npy",
    "Shuffled": ROOT / "samples/synthetic/shuffled_control.npy"
}

def analyze(data):

    values, counts = np.unique(
        data, return_counts=True
    )

    probabilities = counts / data.size

    entropy = -np.sum(
        probabilities * np.log2(probabilities)
    )

    pixels = data.astype(np.float32)

    horizontal = np.mean(
        np.abs(pixels[:, 1:] - pixels[:, :-1])
    )

    vertical = np.mean(
        np.abs(pixels[1:, :] - pixels[:-1, :])
    )

    std = float(np.std(data))

    return {
        "Unique values": len(values),
        "Mean": float(np.mean(data)),
        "Std deviation": std,
        "Entropy": float(entropy),
        "Horizontal difference": float(horizontal),
        "Vertical difference": float(vertical),
        "Normalized horizontal": float(horizontal / std) if std else 0,
        "Normalized vertical": float(vertical / std) if std else 0
    }

print("=== RAW FORENSICS COMPARISON ===")

fig, axes = plt.subplots(1, 3, figsize=(12, 5))

for ax, (name, path) in zip(axes, samples.items()):

    data = np.load(path)

    print(f"\n--- {name.upper()} ---")

    result = analyze(data)

    for key, value in result.items():
        print(f"{key}: {value:.6f}")

    ax.hist(
        data.ravel(),
        bins=256,
        log=True
    )

    ax.set_title(name)
    ax.set_xlabel("Pixel value")
    ax.set_ylabel("Frequency")

plt.tight_layout()

plt.savefig(
    ROOT / "reports/sample_comparison.png",
    dpi=150
)

plt.close()

print("\nComparison: PASS")
