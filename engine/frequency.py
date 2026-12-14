import numpy as np

from engine.bayer import split_channels


def analyze_frequency(
    raw_data,
    channel_name="G1",
    patch_size=1024
):
    if not isinstance(patch_size, int) or not 8 <= patch_size <= 2048:
        raise ValueError("Invalid patch size")

    channels = split_channels(raw_data)
    data = channels[channel_name]["data"]

    h, w = data.shape
    size = min(h, w, patch_size)

    if size < 8:
        raise ValueError("Image too small")

    # Center crop
    y = (h - size) // 2
    x = (w - size) // 2

    patch = data[
        y:y + size,
        x:x + size
    ].astype(np.float64)

    # Remove DC component
    patch -= patch.mean()

    # Reduce boundary artifacts
    window = np.outer(
        np.hanning(size),
        np.hanning(size)
    )

    patch *= window

    # Fast Fourier Transform
    spectrum = np.fft.fftshift(
        np.fft.fft2(patch)
    )

    power = np.abs(spectrum) ** 2

    # Normalized spatial frequency
    frequencies = np.fft.fftshift(
        np.fft.fftfreq(size)
    )

    fy, fx = np.meshgrid(
        frequencies,
        frequencies,
        indexing="ij"
    )

    radius = np.sqrt(fx ** 2 + fy ** 2)

    low_mask = radius < 0.03125

    mid_mask = (
        (radius >= 0.03125) &
        (radius < 0.25)
    )

    high_mask = radius >= 0.25

    total = float(power.sum())

    low_ratio = None
    mid_ratio = None
    high_ratio = None
    centroid = None

    if total > 0:
        low_ratio = float(
            power[low_mask].sum() / total
        )

        mid_ratio = float(
            power[mid_mask].sum() / total
        )

        high_ratio = float(
            power[high_mask].sum() / total
        )

        centroid = float(
            np.sum(radius * power) / total
        )

    return {
        "channel": channel_name,
        "patch_size": size,
        "crop_origin": [y, x],
        "window": "hann",
        "frequency_unit": "cycles_per_pixel",
        "low_frequency_ratio": low_ratio,
        "mid_frequency_ratio": mid_ratio,
        "high_frequency_ratio": high_ratio,
        "spectral_centroid": centroid,
        "total_power": total
    }
