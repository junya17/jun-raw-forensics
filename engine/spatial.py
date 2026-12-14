import numpy as np

from engine.bayer import split_channels


def correlation(a, b):

    if a.size < 2 or b.size < 2:
        return None

    a = a.ravel().astype(np.float64)
    b = b.ravel().astype(np.float64)

    a -= a.mean()
    b -= b.mean()

    denominator = np.sqrt(
        np.dot(a, a) * np.dot(b, b)
    )

    if denominator == 0:
        return None

    value = np.dot(a, b) / denominator

    return float(np.clip(value, -1, 1))


def analyze_spatial(
    raw_data,
    channel_name="G1",
    lags=(1, 2, 4, 8, 16, 32, 64)
):

    channels = split_channels(raw_data)

    data = channels[channel_name]["data"]

    h, w = data.shape

    results = []

    for lag in lags:

        if lag < 1:
            raise ValueError("Invalid lag")

        horizontal = None
        vertical = None

        if lag < w:
            horizontal = correlation(
                data[:, :-lag],
                data[:, lag:]
            )

        if lag < h:
            vertical = correlation(
                data[:-lag, :],
                data[lag:, :]
            )

        results.append({
            "lag": lag,
            "horizontal": horizontal,
            "vertical": vertical
        })

    return {
        "channel": channel_name,
        "shape": list(data.shape),
        "correlations": results
    }
