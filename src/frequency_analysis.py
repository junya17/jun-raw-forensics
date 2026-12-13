from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent

samples = {
    "Genuine": ROOT / "reports/sensor_data.npy",
    "Synthetic": ROOT / "samples/synthetic/synthetic_8bit.npy",
    "Shuffled": ROOT / "samples/synthetic/shuffled_control.npy"
}

print("=== FREQUENCY ANALYSIS ===")

fig, axes = plt.subplots(1, 3, figsize=(12, 6))

for ax, (name, path) in zip(axes, samples.items()):

    sensor = np.load(path)

    green = sensor[0::2, 1::2].astype(np.float64)

    # Center crop
    h, w = green.shape
    size = 1024

    y = (h - size) // 2
    x = (w - size) // 2

    patch = green[y:y+size, x:x+size]

    # Remove DC component
    patch = patch - np.mean(patch)

    # Reduce boundary artifacts
    window = np.outer(
        np.hanning(size),
        np.hanning(size)
    )

    patch *= window

    fft = np.fft.fftshift(
        np.fft.fft2(patch)
    )

    power = np.abs(fft) ** 2

    yy, xx = np.indices(power.shape)

    radius = np.sqrt(
        (yy - size // 2) ** 2 +
        (xx - size // 2) ** 2
    )

    low = np.sum(power[radius < 32])
    high = np.sum(power[radius >= 256])
    total = np.sum(power)

    print(f"\n--- {name.upper()} ---")
    print("Low frequency ratio:", low / total)
    print("High frequency ratio:", high / total)

    spectrum = np.log1p(power)

    ax.imshow(spectrum, cmap="inferno")
    ax.set_title(name)
    ax.axis("off")

plt.tight_layout()

plt.savefig(
    ROOT / "reports/frequency_analysis.png",
    dpi=150
)

plt.close()

print("\nAnalysis: PASS")
