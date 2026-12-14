import numpy as np


def split_channels(raw_data):

    sensor = raw_data["sensor"]
    meta = raw_data["metadata"]

    pattern = meta["bayer_pattern"]
    indices = meta["color_indices"]

    channels = {}
    green_count = 0

    for y in range(2):
        for x in range(2):

            color = pattern[y * 2 + x]

            if color == "G":
                green_count += 1
                name = f"G{green_count}"
            else:
                name = color

            index = indices[y][x]

            channels[name] = {
                "data": sensor[y::2, x::2],
                "color_index": index,
                "black_level":
                    meta["black_levels"][index],
                "white_level": meta["white_level"],
                "position": [y, x]
            }

    return channels


def analyze_bayer(raw_data):

    channels = split_channels(raw_data)

    results = {}

    for name, channel in channels.items():

        data = channel["data"]

        results[name] = {
            "pixel_count": int(data.size),
            "shape": list(data.shape),
            "position": channel["position"],
            "color_index": channel["color_index"],
            "black_level": channel["black_level"],
            "white_level": channel["white_level"],

            "minimum": int(np.min(data)),
            "maximum": int(np.max(data)),
            "mean": float(np.mean(data)),
            "median": float(np.median(data)),
            "std_deviation": float(np.std(data)),
            "unique_values": int(
                np.count_nonzero(
                    np.bincount(data.ravel())
                )
            ),

            "mean_signal_above_black": float(
                np.mean(data) -
                channel["black_level"]
            )
        }

    g1 = channels["G1"]["data"]
    g2 = channels["G2"]["data"]

    h = min(g1.shape[0], g2.shape[0])
    w = min(g1.shape[1], g2.shape[1])

    diff = (
        g1[:h, :w].astype(np.float32) -
        g2[:h, :w].astype(np.float32)
    )

    return {
        "bayer_pattern":
            raw_data["metadata"]["bayer_pattern"],

        "channels": results,

        "green_comparison": {
            "pixel_pairs": int(diff.size),
            "mean_difference": float(np.mean(diff)),
            "std_difference": float(np.std(diff)),
            "mean_absolute_difference": float(
                np.mean(np.abs(diff))
            )
        }
    }
