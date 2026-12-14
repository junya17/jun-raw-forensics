import numpy as np
import pytest


@pytest.fixture
def raw_data():

    rng = np.random.default_rng(42)

    sensor = rng.integers(
        512,
        4096,
        size=(128, 128),
        dtype=np.uint16
    )

    sensor.setflags(write=False)

    return {
        "sensor": sensor,
        "metadata": {
            "filename": "test_sensor",
            "width": 128,
            "height": 128,
            "pixel_count": int(sensor.size),
            "dtype": str(sensor.dtype),
            "storage_bits": 16,
            "bayer_pattern": "RGGB",
            "color_description": "RGBG",
            "color_indices": [
                [0, 1],
                [3, 2]
            ],
            "black_levels": [
                512, 512, 512, 512
            ],
            "white_level": 16383
        }
    }
