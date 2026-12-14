import numpy as np


def analyze_sensor(raw_data):

    sensor = raw_data["sensor"]
    meta = raw_data["metadata"]

    pattern = meta["color_indices"]
    black_levels = meta["black_levels"]
    white = meta["white_level"]

    below_black = 0
    at_black = 0

    # Use the black level of each CFA channel.
    for y in range(2):
        for x in range(2):

            index = pattern[y][x]
            black = black_levels[index]

            channel = sensor[y::2, x::2]

            below_black += int(
                np.count_nonzero(channel < black)
            )

            at_black += int(
                np.count_nonzero(channel == black)
            )

    saturated = int(
        np.count_nonzero(sensor >= white)
    )

    counts = np.bincount(sensor.ravel())

    nonzero = counts[counts > 0]
    probabilities = nonzero / sensor.size

    entropy = -np.sum(
        probabilities * np.log2(probabilities)
    )

    percentiles = [1, 5, 25, 50, 75, 95, 99]

    percentile_values = np.percentile(
        sensor, percentiles
    )

    return {
        "pixel_count": int(sensor.size),

        "minimum": int(np.min(sensor)),
        "maximum": int(np.max(sensor)),
        "mean": float(np.mean(sensor)),
        "median": float(np.median(sensor)),
        "std_deviation": float(np.std(sensor)),

        "unique_values": int(len(nonzero)),
        "entropy_bits": float(entropy),

        "below_black": below_black,
        "at_black": at_black,

        "saturated_pixels": saturated,
        "saturation_percent":
            saturated / sensor.size * 100,

        "percentiles": {
            str(p): float(v)
            for p, v in zip(
                percentiles,
                percentile_values
            )
        },

        "histogram": {
            "values": np.flatnonzero(
                counts
            ).tolist(),
            "counts": nonzero.tolist()
        }
    }
