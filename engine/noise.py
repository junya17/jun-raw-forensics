import numpy as np

from engine.bayer import split_channels


def analyze_noise(
    raw_data,
    channel_name="G1",
    block_size=16
):

    if block_size < 2:
        raise ValueError("Invalid block size")

    channels = split_channels(raw_data)

    channel = channels[channel_name]

    data = channel["data"]

    black = channel["black_level"]
    white = channel["white_level"]

    h, w = data.shape

    bh = h // block_size
    bw = w // block_size

    if bh == 0 or bw == 0:
        raise ValueError("Image too small")

    cropped = data[
        :bh * block_size,
        :bw * block_size
    ]

    blocks = cropped.reshape(
        bh, block_size,
        bw, block_size
    )

    means = blocks.mean(
        axis=(1, 3),
        dtype=np.float64
    ) - black

    variances = blocks.var(
        axis=(1, 3),
        dtype=np.float64
    )

    maximums = blocks.max(axis=(1, 3))

    valid = (
        (maximums < white) &
        (means > 0)
    )

    means = means[valid]
    variances = variances[valid]

    correlation = None

    if (
        means.size > 1
        and np.std(means) > 0
        and np.std(variances) > 0
    ):
        correlation = float(
            np.corrcoef(
                means, variances
            )[0, 1]
        )

    return {
        "channel": channel_name,
        "block_size": block_size,
        "total_blocks": int(bh * bw),
        "valid_blocks": int(means.size),
        "excluded_blocks": int(
            bh * bw - means.size
        ),
        "black_level": black,
        "white_level": white,

        "mean_signal": (
            float(np.mean(means))
            if means.size else None
        ),

        "median_variance": (
            float(np.median(variances))
            if variances.size else None
        ),

        "mean_variance": (
            float(np.mean(variances))
            if variances.size else None
        ),

        "signal_variance_correlation":
            correlation
    }
