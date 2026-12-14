from pathlib import Path
import hashlib

import numpy as np
import rawpy


MAX_FILE_SIZE = 200 * 1024 * 1024
MAX_PIXELS = 60_000_000


def sha256_file(path):
    digest = hashlib.sha256()

    with open(path, "rb") as file:
        for chunk in iter(
            lambda: file.read(1024 * 1024), b""
        ):
            digest.update(chunk)

    return digest.hexdigest()


def load_raw(file_path):
    path = Path(file_path).expanduser().resolve()

    if not path.is_file():
        raise FileNotFoundError(path)

    size = path.stat().st_size

    if not 0 < size <= MAX_FILE_SIZE:
        raise ValueError("Invalid RAW file size")

    original_hash = sha256_file(path)

    with rawpy.imread(str(path)) as raw:

        pattern = raw.raw_pattern

        if pattern is None or pattern.shape != (2, 2):
            raise ValueError("Unsupported sensor pattern")

        visible = raw.raw_image_visible

        if visible.ndim != 2:
            raise ValueError("Unsupported RAW dimensions")

        if not 0 < visible.size <= MAX_PIXELS:
            raise ValueError("Invalid pixel count")

        sensor = visible.copy()

        height, width = sensor.shape

        color_desc = raw.color_desc.decode("ascii")

        # Determine CFA alignment in the visible area.
        visible_pattern = np.array([
            [
                raw.raw_color(
                    raw.sizes.top_margin + y,
                    raw.sizes.left_margin + x
                )
                for x in range(2)
            ]
            for y in range(2)
        ])

        bayer = "".join(
            color_desc[int(index)]
            for index in visible_pattern.ravel()
        )

        if bayer not in ("RGGB", "BGGR", "GRBG", "GBRG"):
            raise ValueError("Unsupported Bayer layout")

        metadata = {
            "filename": path.name,
            "file_size": size,
            "sha256": original_hash,
            "width": width,
            "height": height,
            "pixel_count": int(sensor.size),
            "dtype": str(sensor.dtype),
            "storage_bits": sensor.dtype.itemsize * 8,
            "color_description": color_desc,
            "bayer_pattern": bayer,
            "color_indices": visible_pattern.tolist(),
            "black_levels": [
                int(v)
                for v in raw.black_level_per_channel
            ],
            "white_level": int(raw.white_level),
        }

    if sha256_file(path) != original_hash:
        raise ValueError("Source file changed during analysis")

    sensor.setflags(write=False)

    return {
        "metadata": metadata,
        "sensor": sensor,
    }
