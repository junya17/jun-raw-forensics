import numpy as np

from scipy.ndimage import gaussian_filter
from scipy.stats import skew, kurtosis

from engine.bayer import split_channels
from engine.spatial import correlation


def analyze_residual(
    raw_data,
    channel_name="G1",
    sigma=2.0
):
    if not np.isfinite(sigma) or not 0 < sigma <= 32:
        raise ValueError("Invalid sigma")

    channels = split_channels(raw_data)

    data = channels[channel_name]["data"]

    if min(data.shape) < 2:
        raise ValueError("Image too small")

    signal = data.astype(np.float64)

    # Gaussian smoothing
    smooth = gaussian_filter(
        signal,
        sigma=sigma,
        mode="reflect"
    )

    # Extract residual
    residual = signal - smooth

    mean = float(np.mean(residual))
    std = float(np.std(residual))
    median = float(np.median(residual))

    # Median absolute deviation
    mad = float(
        np.median(
            np.abs(residual - median)
        )
    )

    skewness = None
    excess_kurtosis = None

    if std > 0:
        s = float(
            skew(residual.ravel(), bias=False)
        )

        k = float(
            kurtosis(
                residual.ravel(),
                fisher=True,
                bias=False
            )
        )

        if np.isfinite(s):
            skewness = s

        if np.isfinite(k):
            excess_kurtosis = k

    horizontal = correlation(
        residual[:, :-1],
        residual[:, 1:]
    )

    vertical = correlation(
        residual[:-1, :],
        residual[1:, :]
    )

    return {
        "channel": channel_name,
        "shape": list(residual.shape),
        "sigma": float(sigma),
        "filter": "gaussian",
        "mean": mean,
        "std_deviation": std,
        "median": median,
        "mad": mad,
        "minimum": float(residual.min()),
        "maximum": float(residual.max()),
        "skewness": skewness,
        "excess_kurtosis": excess_kurtosis,
        "horizontal_correlation": horizontal,
        "vertical_correlation": vertical
    }
