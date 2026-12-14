import numpy as np


def analyze_quantization(raw_data):

    sensor = raw_data["sensor"]

    counts = np.bincount(sensor.ravel())

    values = np.flatnonzero(counts)

    gaps = np.diff(values)

    if gaps.size:

        gap_values, gap_counts = np.unique(
            gaps, return_counts=True
        )

        order = np.argsort(gap_counts)[::-1]

        gap_summary = {
            "minimum": int(np.min(gaps)),
            "maximum": int(np.max(gaps)),
            "mean": float(np.mean(gaps)),
            "median": float(np.median(gaps)),
            "most_common": [
                {
                    "gap": int(gap_values[i]),
                    "count": int(gap_counts[i])
                }
                for i in order[:10]
            ]
        }

    else:
        gap_summary = None

    modulo = {}

    for mod in [2, 4, 8, 16, 32, 64]:

        histogram = np.zeros(
            mod, dtype=np.int64
        )

        np.add.at(
            histogram,
            values % mod,
            counts[values]
        )

        percentages = (
            histogram / sensor.size * 100
        )

        modulo[str(mod)] = {
            "counts": histogram.tolist(),
            "percentages": percentages.tolist()
        }

    bit_distribution = {}

    storage_bits = (
        raw_data["metadata"]["storage_bits"]
    )

    for bit in range(min(storage_bits, 16)):

        mask = ((values >> bit) & 1) == 1

        ones = int(np.sum(counts[values[mask]]))

        zeros = int(sensor.size) - ones

        bit_distribution[str(bit)] = {
            "zeros": zeros,
            "ones": ones,
            "ones_percent":
                ones / sensor.size * 100
        }

    return {
        "unique_values": int(values.size),
        "value_gaps": gap_summary,
        "modulo": modulo,
        "bit_distribution": bit_distribution
    }
